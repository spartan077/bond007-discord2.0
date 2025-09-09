import discord
from discord import app_commands
from discord.ext import commands
import json
from datetime import datetime, timedelta

def setup_stats_command(bot):
    @bot.tree.command(name="stats", description="Show bot usage statistics")
    async def stats_command(interaction: discord.Interaction):
        """Show bot usage statistics"""
        
        # Check if user has admin permissions
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(
                "❌ You need administrator permissions to use this command.",
                ephemeral=True
            )
            return
            
        # Get server config
        config = bot.get_server_config(interaction.guild.id)
        
        # Calculate statistics
        total_servers = len(bot.server_configs)
        total_monitored_channels = sum(len(cfg.get('monitored_channels', [])) for cfg in bot.server_configs.values())
        
        # Create stats embed
        embed = discord.Embed(
            title="📊 Bot Statistics",
            description="Current usage statistics for the misinformation detection bot.",
            color=discord.Color.blue()
        )
        
        # Add general stats
        embed.add_field(
            name="🌐 General Statistics",
            value=f"**Servers:** {total_servers}\n"
                  f"**Total Monitored Channels:** {total_monitored_channels}\n"
                  f"**Bot Uptime:** {datetime.now() - bot.user.created_at}",
            inline=False
        )
        
        # Add server-specific stats
        embed.add_field(
            name="🏠 This Server",
            value=f"**Monitored Channels:** {len(config.get('monitored_channels', []))}\n"
                  f"**Auto Analysis:** {'Enabled' if config.get('auto_analyze', True) else 'Disabled'}\n"
                  f"**Threshold:** {config.get('threshold', 'medium').title()}\n"
                  f"**Output Channel:** {f'<#{config.get(\"output_channel\")}>' if config.get('output_channel') else 'Same Channel'}",
            inline=False
        )
        
        # Add API rate limits
        embed.add_field(
            name="🔧 API Rate Limits",
            value=f"**Discord API:** {bot.api_limits['discord']['calls']}/60 per minute\n"
                  f"**Gemini API:** {bot.api_limits['gemini']['calls']}/60 per minute\n"
                  f"**Brave Search:** {bot.api_limits['brave']['calls']}/60 per minute",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)