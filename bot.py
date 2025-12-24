import discord
from discord import app_commands
from discord.ext import commands
import json
import os

# ================= CONFIG =================

TOKEN = os.getenv("DISCORD_TOKEN")  # Set this in Replit Secrets
DATA_FILE = "data.json"
MAX_TEAMS = 20

# ================= BOT SETUP =================

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree

# ================= DATA HELPERS =================

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"open": False, "teams": []}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def is_open():
    return load_data()["open"]

def set_open(value: bool):
    data = load_data()
    data["open"] = value
    save_data(data)

# ================= EVENTS =================

@bot.event
async def on_ready():
    await tree.sync()
    print(f"✅ Logged in as {bot.user}")
    print("✅ Slash commands synced")

# ================= SLASH COMMANDS =================

@tree.command(name="scrims_open", description="Open scrims registration")
@app_commands.checks.has_permissions(administrator=True)
async def scrims_open(interaction: discord.Interaction):
    set_open(True)
    await interaction.response.send_message(
        "✅ **Scrims registration is now OPEN**", ephemeral=False
    )

@tree.command(name="scrims_close", description="Close scrims registration")
@app_commands.checks.has_permissions(administrator=True)
async def scrims_close(interaction: discord.Interation):
    set_open(False)
    await interaction.response.send_message(
        "🔒 **Scrims registration is now CLOSED**", ephemeral=False
    )

@tree.command(name="register", description="Register your team")
@app_commands.describe(team_name="Enter your team name")
async def register(interaction: discord.Interaction, team_name: str):
    data = load_data()

    if not data["open"]:
        await interaction.response.send_message(
            "❌ Registration is currently **CLOSED**", ephemeral=True
        )
        return

    if team_name in data["teams"]:
        await interaction.response.send_message(
            "⚠️ This team is already registered.", ephemeral=True
        )
        return

    if len(data["teams"]) >= MAX_TEAMS:
        await interaction.response.send_message(
            "🚫 Slots are **FULL**.", ephemeral=True
        )
        return

    data["teams"].append(team_name)
    save_data(data)

    await interaction.response.send_message(
        f"✅ **{team_name}** registered successfully!",
        ephemeral=False
    )

@tree.command(name="slots", description="View registered teams")
async def slots(interaction: discord.Interaction):
    data = load_data()

    if not data["teams"]:
        await interaction.response.send_message(
            "📭 No teams registered yet.", ephemeral=True
        )
        return

    msg = "\n".join([f"{i+1}. {team}" for i, team in enumerate(data["teams"])])
    await interaction.response.send_message(
        f"📋 **Registered Teams ({len(data['teams'])}/{MAX_TEAMS})**\n{msg}",
        ephemeral=False
    )

# ================= ERROR HANDLING =================

@scrims_open.error
@scrims_close.error
async def admin_error(interaction: discord.Interaction, error):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message(
            "❌ You must be an **Administrator** to use this command.",
            ephemeral=True
        )

# ================= RUN BOT =================

bot.run(TOKEN)
