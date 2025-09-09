import discord
from discord import app_commands
from discord.ext import commands
import asyncio

def setup_scan_command(bot):
    @bot.tree.command(name="scan-message", description="Analyze a specific message for misinformation")
    @app_commands.describe(message_id="The ID of the message to scan")
    async def scan_command(interaction: discord.Interaction, message_id: str):
        """Analyze a specific message for misinformation"""
        
        try:
            # Convert message_id to integer
            msg_id = int(message_id)
            
            # Try to get the message
            message = await interaction.channel.fetch_message(msg_id)
            
            if not message:
                await interaction.response.send_message(
                    "❌ Message not found. Make sure the message ID is correct and the message is in this channel.",
                    ephemeral=True
                )
                return
                
            # Check if message has attachments
            if not message.attachments:
                await interaction.response.send_message(
                    "❌ This message doesn't have any attachments to analyze.",
                    ephemeral=True
                )
                return
                
            # Get server config
            config = bot.get_server_config(interaction.guild.id)
            
            # Show processing message
            await interaction.response.send_message("🔍 Scanning message... This may take a moment.")
            
            # Analyze each attachment
            for attachment in message.attachments:
                if any(attachment.filename.lower().endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.gif', '.mp4', '.mov', '.mp3', '.wav']):
                    await bot.analyze_attachment(message, attachment, config)
                    
        except ValueError:
            await interaction.response.send_message(
                "❌ Invalid message ID. Please provide a valid message ID.",
                ephemeral=True
            )
        except discord.NotFound:
            await interaction.response.send_message(
                "❌ Message not found. Make sure the message ID is correct and the message is in this channel.",
                ephemeral=True
            )
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Error scanning message: {str(e)}",
                ephemeral=True
            )