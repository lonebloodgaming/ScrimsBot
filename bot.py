import os
import json
import discord
from discord import app_commands
from flask import Flask
from threading import Thread

# -----------------------
# Flask keep-alive (Replit)
# -----------------------
app = Flask("")

@app.route("/")
def home():
    return "Bot is running"

def run_web():
    app.run(host="0.0.0.0", port=8080)

Thread(target=run_web).start()

# -----------------------
# Discord bot (SLASH ONLY)
# -----------------------
intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

TOKEN = os.getenv("TOKEN")

DATA_FILE = "data/scrims.json"
SCRIMS_OPEN_FILE = "data/status.json"

os.makedirs("data", exist_ok=True)

# Initialize files if missing
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump([], f)

if not os.path.exists(SCRIMS_OPEN_FILE):
    with open(SCRIMS_OPEN_FILE, "w") as f:
        json.dump({"open": False}, f)

def is_open():
    with open(SCRIMS_OPEN_FILE) as f:
        return json.load(f)["open"]

def set_open(value: bool):
    with open(SCRIMS_OPEN_FILE, "w") as f:
        json.dump({"open": value}, f)

# -----------------------
# EVENTS
# -----------------------
@client.event
async def on_ready():
    await tree.sync()
    print(f"✅ Logged in as {client.user}")
    print("✅ Slash commands synced")

# -----------------------
# SLASH COMMANDS
# -----------------------

@tree.command(name="open", description="Open scrims registration")
async def open_scrims(interaction: discord.Interaction):
    set_open(True)
    await interaction.response.send_message("✅ Scrims registration is now **OPEN**")

@tree.command(name="close", description="Close scrims registration")
async def close_scrims(interaction: discord.Interaction):
    set_open(False)
    await interaction.response.send_message("🔒 Scrims registration is now **CLOSED**")

@tree.command(name="register", description="Register your team")
@app_commands.describe(team_name="Your team name")
async def register(interaction: discord.Interaction, team_name: str):
    if not is_open():
        await interaction.response.send_message(
            "❌ Registration is currently **closed**",
            ephemeral=True
        )
        return

    with open(DATA_FILE) as f:
        teams = json.load(f)

    teams.append({
        "team": team_name,
        "registered_by": interaction.user.name
    })

    with open(DATA_FILE, "w") as f:
        json.dump(teams, f, indent=4)

    await interaction.response.send_message(
        f"✅ Team **{team_name}** registered successfully!"
    )

@tree.command(name="slots", description="Show registered teams")
async def slots(interaction: discord.Interaction):
    with open(DATA_FILE) as f:
        teams = json.load(f)

    if not teams:
        await interaction.response.send_message("📭 No teams registered yet")
        return

    msg = "\n".join([f"{i+1}. {t['team']}" for i, t in enumerate(teams)])
    await interaction.response.send_message(
        f"📋 **Registered Teams ({len(teams)}):**\n{msg}"
    )

# -----------------------
# START BOT
# -----------------------
client.run(TOKEN)
