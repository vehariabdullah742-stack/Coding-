import os
import datetime
import discord
from discord.ext import commands
from discord import app_commands, Interaction, ButtonStyle
from discord.ui import View, button, Button

# ==================== ⚙️ CUSTOM CONFIGURATION ====================

# 1. Panel (Jo /ticket type karne par aata hai)
PANEL_TITLE = "🎫 Support Panel"
PANEL_DESC = "Aapko koi help chahiye? Niche button par click karke ticket open karein!"
PANEL_BUTTON_TEXT = "📩 Ticket Open Karein"

# 2. Inside Ticket Channel (Jo private room banta hai)
TICKET_WELCOME_TITLE = "Welcome to Support!"
TICKET_WELCOME_DESC = "Admin aapki request ka reply jald karega. Ticket close karne ke liye niche button dabayein."
TICKET_CLOSE_BTN_TEXT = "🔒 Close Ticket"

# 3. Logs Settings (Log messages is channel name me jayenge)
LOGS_CHANNEL_NAME = "ticket-logs"

# ==================================================================

intents = discord.Intents.default()
intents.guilds = True

class TicketBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        await self.tree.sync()
        self.add_view(CreateTicketView())
        self.add_view(CloseTicketView())

bot = TicketBot()

# --- HELPER FUNCTION: LOG SEND KARNE KE LIYE ---
async def send_log(guild: discord.Guild, embed: discord.Embed):
    log_channel = discord.utils.get(guild.text_channels, name=LOGS_CHANNEL_NAME)
    if log_channel:
        await log_channel.send(embed=embed)

# --- BUTTON: INSIDE THE TICKET CHANNEL ---
class CloseTicketView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @button(label=TICKET_CLOSE_BTN_TEXT, style=ButtonStyle.red, custom_id="close_ticket_btn")
    async def close_ticket(self, interaction: Interaction, button: Button):
        await interaction.response.send_message("❌ Ticket 5 seconds me delete ho jayega...")
        
        # Log Embed Creation
        log_embed = discord.Embed(
            title="🔒 Ticket Closed",
            color=discord.Color.red(),
            timestamp=discord.utils.utcnow()
        )
        log_embed.add_field(name="Ticket Channel", value=interaction.channel.name, inline=True)
        log_embed.add_field(name="Closed By", value=f"{interaction.user.mention} ({interaction.user.name})", inline=True)
        
        await send_log(interaction.guild, log_embed)

        await discord.utils.sleep_until(discord.utils.utcnow() + datetime.timedelta(seconds=5))
        await interaction.channel.delete(reason="Ticket Closed")

# --- BUTTON: INITIAL TICKET PANEL ---
class CreateTicketView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @button(label=PANEL_BUTTON_TEXT, style=ButtonStyle.green, custom_id="open_ticket_btn")
    async def open_ticket(self, interaction: Interaction, button: Button):
        guild = interaction.guild
        user = interaction.user

        # Prevent duplicate tickets
        channel_name = f"ticket-{user.name.lower()}"
        existing_channel = discord.utils.get(guild.channels, name=channel_name)
        
        if existing_channel:
            return await interaction.response.send_message(
                f"Aapka pehle se ek ticket open hai: {existing_channel.mention}", ephemeral=True
            )

        # Private Permissions
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }

        # Create Private Channel
        ticket_channel = await guild.create_text_channel(
            name=channel_name,
            overwrites=overwrites,
            reason=f"Ticket created by {user.name}"
        )

        # Inside Ticket Message
        embed = discord.Embed(
            title=TICKET_WELCOME_TITLE,
            description=f"Hey {user.mention}!\n{TICKET_WELCOME_DESC}",
            color=discord.Color.blue()
        )

        await ticket_channel.send(embed=embed, view=CloseTicketView())
        await interaction.response.send_message(f"Aapka ticket create ho gaya hai: {ticket_channel.mention}", ephemeral=True)

        # Send Open Log
        log_embed = discord.Embed(
            title="📥 New Ticket Opened",
            color=discord.Color.green(),
            timestamp=discord.utils.utcnow()
        )
        log_embed.add_field(name="Opened By", value=f"{user.mention} ({user.name})", inline=True)
        log_embed.add_field(name="Channel", value=ticket_channel.mention, inline=True)
        
        await send_log(guild, log_embed)

# --- SLASH COMMAND: /ticket ---
@bot.tree.command(name="ticket", description="Ticket Panel bhejne ke liye command.")
@app_commands.checks.has_permissions(administrator=True)
async def ticket_panel(interaction: Interaction):
    embed = discord.Embed(
        title=PANEL_TITLE,
        description=PANEL_DESC,
        color=discord.Color.green()
    )
    await interaction.channel.send(embed=embed, view=CreateTicketView())
    await interaction.response.send_message("Ticket panel successfully bhej diya gaya!", ephemeral=True)

# ==================== 🔑 BOT RUN ====================
# Niche "MTUyOTM4MDU2NzQ0MTczNTc3MA.Gc-tUw.PoCRPKMadKGtC_FpgPFlcmpEhpFrVUv79t2Ek8" ko hata kar apna token paste karein!
# (Example: bot.run("MTI0NTY3ODkwMTIzNDU2Nzg5MA.G1xYzA..."))

bot.run("MTUyOTM4MDU2NzQ0MTczNTc3MA.Gc-tUw.PoCRPKMadKGtC_FpgPFlcmpEhpFrVUv79t2Ek8")