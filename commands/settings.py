import discord
from discord import app_commands
from discord.ext import commands
import json
from typing import Optional

def setup_settings_command(bot):
    @bot.tree.command(name="settings", description="Configure bot settings for this server")
    @app_commands.describe(
        threshold="Set sensitivity threshold (low/medium/high)",
        auto_analyze="Enable/disable automatic analysis",
        output_channel="Set channel for analysis results"
    )
    @app_commands.choices(threshold=[
        app_commands.Choice(name="Low", value="low"),
        app_commands.Choice(name="Medium", value="medium"),
        app_commands.Choice(name="High", value="high")
    ])
    @app_commands.choices(auto_analyze=[
        app_commands.Choice(name="Enable", value="true"),
        app_commands.Choice(name="Disable", value="false")
    ])
    async def settings_command(
        interaction: discord.Interaction,
        threshold: Optional[app_commands.Choice[str]] = None,
        auto_analyze: Optional[app_commands.Choice[str]] = None,
        output_channel: Optional[discord.TextChannel] = None
    ):
        """Configure bot settings for this server"""
        
        # Check if user has admin permissions
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(
                "❌ You need administrator permissions to use this command.",
                ephemeral=True
            )
            return
            
        # Get current config
        config = bot.get_server_config(interaction.guild.id)
        
        # Update config based on parameters
        if threshold:
            config['threshold'] = threshold.value
            
        if auto_analyze:
            config['auto_analyze'] = auto_analyze.value == 'true'
            
        if output_channel:
            config['output_channel'] = str(output_channel.id)
            
        # Save config
        await bot.save_server_configs()
        
        # Create response embed
        embed = discord.Embed(
            title="⚙️ Bot Settings Updated",
            description="Settings have been updated successfully.",
            color=discord.Color.blue()
        )
        
        # Add current settings
        embed.add_field(
            name="Current Settings",
            value=f"**Threshold:** {config['threshold'].title()}\n"
                  f"**Auto Analysis:** {'Enabled' if config['auto_analyze'] else 'Disabled'}\n"
                  f"**Output Channel:** {f'<#{config[\"output_channel\"]}>' if config['output_channel'] else 'Same Channel'}\n"
                  f"**Monitored Channels:** {len(config['monitored_channels'])}",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @bot.tree.command(name="channels", description="Manage monitored channels")
    @app_commands.describe(
        action="Add or remove channel",
        channel="The channel to manage"
    )
    @app_commands.choices(action=[
        app_commands.Choice(name="Add", value="add"),
        app_commands.Choice(name="Remove", value="remove")
    ])
    async def channels_command(
        interaction: discord.Interaction,
        action: app_commands.Choice[str],
        channel: discord.TextChannel
    ):
        """Manage monitored channels"""
        
        # Check if user has admin permissions
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(
                "❌ You need administrator permissions to use this command.",
                ephemeral=True
            )
            return
            
        # Get current config
        config = bot.get_server_config(interaction.guild.id)
        channel_id = str(channel.id)
        
        if action.value == "add":
            if channel_id not in config['monitored_channels']:
                config['monitored_channels'].append(channel_id)
                await bot.save_server_configs()
                await interaction.response.send_message(
                    f"✅ {channel.mention} added to monitored channels.",
                    ephemeral=True
                )
            else:
                await interaction.response.send_message(
                    f"❌ {channel.mention} is already being monitored.",
                    ephemeral=True
                )
        else:  # remove
            if channel_id in config['monitored_channels']:
                config['monitored_channels'].remove(channel_id)
                await bot.save_server_configs()
                await interaction.response.send_message(
                    f"✅ {channel.mention} removed from monitored channels.",
                    ephemeral=True
                )
            else:
                await interaction.response.send_message(
                    f"❌ {channel.mention} is not being monitored.",
                    ephemeral=True
                )