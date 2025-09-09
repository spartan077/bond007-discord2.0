import discord
import asyncio
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import google.generativeai as genai
import aiohttp
from dotenv import load_dotenv
import io
import logging

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MisinformationBot(discord.Client):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.tree = discord.app_commands.CommandTree(self)
        self.analyses_queue = asyncio.Queue()
        self.server_configs = {}
        self.api_limits = {
            'discord': {'calls': 0, 'reset_time': datetime.now() + timedelta(minutes=1)},
            'gemini': {'calls': 0, 'reset_time': datetime.now() + timedelta(minutes=1)},
            'brave': {'calls': 0, 'reset_time': datetime.now() + timedelta(minutes=1)}
        }
        
        # Configure Gemini
        genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
        self.gemini_flash = genai.GenerativeModel('gemini-2.0-flash')
        self.gemini_pro = genai.GenerativeModel('gemini-2.5-pro')
        
        # Brave Search API
        self.brave_api_key = os.getenv('BRAVE_SEARCH_API_KEY')
        
    async def setup_hook(self):
        await self.tree.sync()
        logger.info("Command tree synced")
        
    async def on_ready(self):
        logger.info(f'Logged in as {self.user} (ID: {self.user.id})')
        logger.info('Bot is ready to detect misinformation!')
        await self.load_server_configs()
        
    async def load_server_configs(self):
        """Load server configurations from file"""
        try:
            with open('server_configs.json', 'r') as f:
                self.server_configs = json.load(f)
        except FileNotFoundError:
            self.server_configs = {}
            
    async def save_server_configs(self):
        """Save server configurations to file"""
        with open('server_configs.json', 'w') as f:
            json.dump(self.server_configs, f, indent=2)
            
    def get_server_config(self, guild_id: int) -> Dict:
        """Get or create server configuration"""
        if str(guild_id) not in self.server_configs:
            self.server_configs[str(guild_id)] = {
                'monitored_channels': [],
                'threshold': 'medium',
                'auto_analyze': True,
                'output_channel': None,
                'ephemeral_responses': False
            }
        return self.server_configs[str(guild_id)]
        
    async def check_rate_limit(self, api: str, limit: int = 60) -> bool:
        """Check if we're within rate limits"""
        now = datetime.now()
        if now > self.api_limits[api]['reset_time']:
            self.api_limits[api]['calls'] = 0
            self.api_limits[api]['reset_time'] = now + timedelta(minutes=1)
            
        if self.api_limits[api]['calls'] < limit:
            self.api_limits[api]['calls'] += 1
            return True
        return False

bot = MisinformationBot(intents=discord.Intents.all())

# Import commands after bot initialization
from commands.analyze import setup_analyze_command
from commands.settings import setup_settings_command
from commands.scan import setup_scan_command
from commands.stats import setup_stats_command
from commands.help import setup_help_command

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
        
    # Check if message is in monitored channel
    config = bot.get_server_config(message.guild.id)
    if str(message.channel.id) not in config['monitored_channels']:
        return
        
    # Check if message has attachments
    if message.attachments and config['auto_analyze']:
        for attachment in message.attachments:
            if any(attachment.filename.lower().endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.gif', '.mp4', '.mov', '.mp3', '.wav']):
                await bot.analyses_queue.put({
                    'type': 'attachment',
                    'message': message,
                    'attachment': attachment,
                    'config': config
                })

async def process_analysis_queue():
    """Process the analysis queue"""
    while True:
        try:
            analysis_task = await bot.analyses_queue.get()
            
            if analysis_task['type'] == 'attachment':
                await analyze_attachment(
                    analysis_task['message'],
                    analysis_task['attachment'],
                    analysis_task['config']
                )
                
        except Exception as e:
            logger.error(f"Error processing analysis: {e}")
            
async def analyze_attachment(message: discord.Message, attachment: discord.Attachment, config: Dict):
    """Analyze an attachment for misinformation"""
    try:
        # Download attachment
        file_data = await attachment.read()
        file_ext = attachment.filename.lower().split('.')[-1]
        
        # Stage 1: Content Analysis with Gemini Flash
        stage1_result = await stage1_analysis(file_data, file_ext)
        
        # Stage 2: Misinformation Evaluation with Gemini Pro + Brave Search
        stage2_result = await stage2_analysis(stage1_result)
        
        # Create response embed
        embed = create_analysis_embed(stage1_result, stage2_result, message.author)
        
        # Send response
        if config['output_channel']:
            channel = bot.get_channel(int(config['output_channel']))
            await channel.send(embed=embed)
        else:
            await message.channel.send(embed=embed)
            
    except Exception as e:
        logger.error(f"Error analyzing attachment: {e}")
        await message.channel.send("Error analyzing attachment. Please try again later.")

async def stage1_analysis(file_data: bytes, file_ext: str) -> Dict:
    """Stage 1: Content Analysis with Gemini 2.0 Flash"""
    try:
        if not await bot.check_rate_limit('gemini'):
            raise Exception("Rate limit exceeded for Gemini API")
            
        # Create prompt based on file type
        if file_ext in ['png', 'jpg', 'jpeg', 'gif']:
            prompt = """Analyze this image and provide:
1. A detailed description of what's shown
2. Any text visible in the image
3. Any signs of manipulation or editing
4. Key claims or statements made
5. Overall credibility assessment

Format your response as JSON with keys: description, text_content, manipulation_indicators, claims, credibility_score"""
            
            # Convert image bytes to PIL Image
            from PIL import Image
            image = Image.open(io.BytesIO(file_data))
            response = bot.gemini_flash.generate_content([prompt, image])
            
        elif file_ext in ['mp4', 'mov']:
            prompt = """Analyze this video content and provide:
1. Summary of visual content
2. Audio transcript if present
3. Any suspicious elements or manipulations
4. Key claims made
5. Credibility assessment

Format your response as JSON with keys: description, transcript, suspicious_elements, claims, credibility_score"""
            
            # For video, we'll need to handle differently
            response = bot.gemini_flash.generate_content([prompt, "Video file received"])
            
        else:  # Audio files
            prompt = """Analyze this audio content and provide:
1. Transcript of speech
2. Summary of content
3. Any suspicious claims or misinformation
4. Speaker credibility indicators
5. Overall assessment

Format your response as JSON with keys: transcript, summary, suspicious_claims, credibility_indicators, assessment"""
            
            response = bot.gemini_flash.generate_content([prompt, "Audio file received"])
            
        return {
            'stage': 1,
            'model': 'gemini-2.0-flash',
            'result': response.text,
            'timestamp': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Stage 1 analysis error: {e}")
        return {
            'stage': 1,
            'model': 'gemini-2.0-flash',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }

async def stage2_analysis(stage1_result: Dict) -> Dict:
    """Stage 2: Misinformation Evaluation with Gemini 2.5 Pro + Brave Search"""
    try:
        if not await bot.check_rate_limit('gemini'):
            raise Exception("Rate limit exceeded for Gemini API")
            
        # Extract claims from stage 1
        claims_text = stage1_result.get('result', '')
        
        # Search for verification using Brave Search API
        search_results = await brave_search_claims(claims_text)
        
        # Create evaluation prompt
        prompt = f"""Based on the following content analysis and web search results, evaluate for misinformation:

Content Analysis:
{claims_text}

Web Search Results:
{json.dumps(search_results, indent=2)}

Provide a comprehensive assessment including:
1. Risk level (Low/Medium/High)
2. Confidence score (0-100)
3. Key evidence from search results
4. Detailed explanation of assessment
5. Sources used for verification

Format your response as JSON with keys: risk_level, confidence_score, evidence, explanation, sources"""
        
        response = bot.gemini_pro.generate_content(prompt)
        
        return {
            'stage': 2,
            'model': 'gemini-2.5-pro',
            'search_results': search_results,
            'result': response.text,
            'timestamp': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Stage 2 analysis error: {e}")
        return {
            'stage': 2,
            'model': 'gemini-2.5-pro',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }

async def brave_search_claims(claims_text: str) -> List[Dict]:
    """Search for claims using Brave Search API"""
    try:
        if not await bot.check_rate_limit('brave'):
            raise Exception("Rate limit exceeded for Brave Search API")
            
        # Extract key claims from the text
        claims = claims_text.split('.')[:5]  # Take first 5 sentences as search queries
        
        search_results = []
        
        for claim in claims:
            if len(claim.strip()) > 10:  # Only search if claim is substantial
                async with aiohttp.ClientSession() as session:
                    url = f"https://api.search.brave.com/res/v1/web/search"
                    params = {
                        'q': claim.strip(),
                        'count': 3,
                        'search_lang': 'en'
                    }
                    headers = {
                        'X-Subscription-Token': bot.brave_api_key,
                        'Accept': 'application/json'
                    }
                    
                    async with session.get(url, params=params, headers=headers) as response:
                        if response.status == 200:
                            data = await response.json()
                            if 'web' in data and 'results' in data['web']:
                                for result in data['web']['results'][:3]:
                                    search_results.append({
                                        'title': result.get('title', ''),
                                        'url': result.get('url', ''),
                                        'description': result.get('description', ''),
                                        'query': claim.strip()
                                    })
        
        return search_results
        
    except Exception as e:
        logger.error(f"Brave search error: {e}")
        return []

def create_analysis_embed(stage1_result: Dict, stage2_result: Dict, author: discord.User) -> discord.Embed:
    """Create a rich embed for analysis results"""
    
    # Parse risk level from stage 2 result
    risk_level = "Medium"
    color = discord.Color.yellow()
    
    if 'result' in stage2_result:
        try:
            # Try to parse JSON response
            import json
            result_data = json.loads(stage2_result['result'])
            risk_level = result_data.get('risk_level', 'Medium')
            confidence = result_data.get('confidence_score', 50)
            
            if risk_level.lower() == 'low':
                color = discord.Color.green()
            elif risk_level.lower() == 'high':
                color = discord.Color.red()
                
        except:
            risk_level = "Medium"
            confidence = 50
    
    # Create embed
    embed = discord.Embed(
        title=f"🔍 Misinformation Analysis - {risk_level.upper()} Risk",
        description=f"Analysis completed for content by {author.mention}",
        color=color,
        timestamp=datetime.now()
    )
    
    # Add analysis summary
    embed.add_field(
        name="📊 Analysis Summary",
        value=f"**Stage 1:** Content analyzed with Gemini 2.0 Flash\n**Stage 2:** Fact-checked with Gemini 2.5 Pro + Brave Search\n**Risk Level:** {risk_level}\n**Confidence:** {confidence}%",
        inline=False
    )
    
    # Add stage 1 findings
    if 'result' in stage1_result:
        stage1_summary = stage1_result['result'][:500] + "..." if len(stage1_result['result']) > 500 else stage1_result['result']
        embed.add_field(
            name="🔍 Stage 1: Content Analysis",
            value=stage1_summary,
            inline=False
        )
    
    # Add stage 2 findings
    if 'result' in stage2_result:
        stage2_summary = stage2_result['result'][:500] + "..." if len(stage2_result['result']) > 500 else stage2_result['result']
        embed.add_field(
            name="🔍 Stage 2: Misinformation Evaluation",
            value=stage2_summary,
            inline=False
        )
    
    # Add footer
    embed.set_footer(text=f"Powered by Google Gemini & Brave Search | Analysis ID: {id(stage1_result)}")
    
    return embed

# Setup commands
setup_analyze_command(bot)
setup_settings_command(bot)
setup_scan_command(bot)
setup_stats_command(bot)
setup_help_command(bot)

if __name__ == "__main__":
    # Start the analysis queue processor
    asyncio.run(process_analysis_queue())
    
    # Run the bot
    bot.run(os.getenv('DISCORD_TOKEN'))