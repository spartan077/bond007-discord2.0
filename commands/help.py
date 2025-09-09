import discord
from discord import app_commands
from discord.ext import commands

def setup_help_command(bot):
    @bot.tree.command(name="help", description="Show all available commands and features")
    async def help_command(interaction: discord.Interaction):
        """Show all available commands and features"""
        
        # Create help embed
        embed = discord.Embed(
            title="🔍 Misinformation Detection Bot - Help",
            description="A Discord bot that detects multimodal misinformation using AI and web search.",
            color=discord.Color.blue()
        )
        
        # Add commands
        embed.add_field(
            name="🔧 Commands",
            value=(
                "**/analyze** `[attachment]` - Manually analyze an image, video, or audio file\n"
                "**/scan-message** `[message_id]` - Analyze a specific message\n"
                "**/settings** `[threshold]` `[auto_analyze]` `[output_channel]` - Configure bot settings\n"
                "**/channels** `[action]` `[channel]` - Manage monitored channels\n"
                "**/stats** - Show bot usage statistics\n"
                "**/help** - Show this help message"
            ),
            inline=False
        )
        
        # Add features
        embed.add_field(
            name="✨ Features",
            value=(
                "🔍 **Two-Stage AI Analysis:**\n"
                "   • Stage 1: Content analysis with Gemini 2.0 Flash\n"
                "   • Stage 2: Fact-checking with Gemini 2.5 Pro + Brave Search\n\n"
                "🎨 **Rich Response System:**\n"
                "   • Color-coded risk levels (🟢 Low, 🟡 Medium, 🔴 High)\n"
                "   • Detailed analysis with confidence scores\n"
                "   • Evidence sources and explanations\n\n"
                "⚙️ **Server Customization:**\n"
                "   • Configure sensitivity thresholds\n"
                "   • Set specific channels to monitor\n"
                "   • Enable/disable automatic analysis\n"
                "   • Choose output channels for results"
            ),
            inline=False
        )
        
        # Add setup info
        embed.add_field(
            name="🚀 Setup",
            value=(
                "1. Use `/settings` to configure the bot for your server\n"
                "2. Use `/channels add` to add channels to monitor\n"
                "3. Set your preferred sensitivity level\n"
                "4. Enable automatic analysis for real-time detection"
            ),
            inline=False
        )
        
        # Add footer
        embed.set_footer(text="Powered by Google Gemini & Brave Search")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)