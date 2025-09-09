import discord
from discord import app_commands
from discord.ext import commands
import asyncio
import io
from PIL import Image
import json

async def analyze_attachment(ctx, attachment, config):
    """Analyze an attachment for misinformation"""
    try:
        # Download attachment
        file_data = await attachment.read()
        file_ext = attachment.filename.lower().split('.')[-1]
        
        # Show processing message
        processing_msg = await ctx.respond("🔍 Analyzing content... This may take a moment.")
        
        # Stage 1: Content Analysis with Gemini Flash
        stage1_result = await ctx.bot.stage1_analysis(file_data, file_ext)
        
        # Stage 2: Misinformation Evaluation with Gemini Pro + Brave Search
        stage2_result = await ctx.bot.stage2_analysis(stage1_result)
        
        # Create response embed
        embed = ctx.bot.create_analysis_embed(stage1_result, stage2_result, ctx.author)
        
        # Edit the response with results
        await processing_msg.edit(content=None, embed=embed)
        
    except Exception as e:
        await ctx.respond(f"❌ Error analyzing attachment: {str(e)}")

def setup_analyze_command(bot):
    @bot.tree.command(name="analyze", description="Analyze an attachment for misinformation")
    @app_commands.describe(attachment="The image, video, or audio file to analyze")
    async def analyze_command(interaction: discord.Interaction, attachment: discord.Attachment):
        """Analyze an attachment for misinformation"""
        
        # Check if attachment is valid
        valid_types = ['.png', '.jpg', '.jpeg', '.gif', '.mp4', '.mov', '.mp3', '.wav']
        if not any(attachment.filename.lower().endswith(ext) for ext in valid_types):
            await interaction.response.send_message(
                "❌ Please provide a valid image, video, or audio file.",
                ephemeral=True
            )
            return
            
        # Get server config
        config = bot.get_server_config(interaction.guild.id)
        
        # Start analysis
        await analyze_attachment(interaction, attachment, config)