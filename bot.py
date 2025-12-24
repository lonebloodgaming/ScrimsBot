import discord
from discord.ext import commands
from discord import app_commands
import json
import os
from config import TOKEN, ADMIN_ROLE, POINTS_TABLE

# ------------------- Flask server for Render -------------------
from flask import Flask
from threading import Thread

app = Flask("")

@app.route("/")
def home():
    return "Bot is running"

def run():
    port = int(os.environ.get("PORT", 10000))  # Use Render's assigned port
    app.run(host="0.0.0.0", port=port)

Thread(target=run).start()
# --------------------------------------------------------------

# ------------------- Discord Bot Setup ------------------------
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

DATA_FILE = "data/scrims.json"

scrims = {
    "open": False,
    "teams": []
}

def save():
    with open(DATA_FILE, "w") as f:
        json.dump(scrims, f, indent=2)

def load():
    global scrims
    try:
        with open(DATA_FILE) as f:
            scrims = json.load(f)
    except FileNotFoundError:
        save()

@bot.event
async def on_ready():
    load()
    await bot.tree.sync()
    print("Scrims bot ready")
# --------------------------------------------------------------

# ------------------- Commands ------------------------
# Open registration
@bot.tree.command(name="open")
@app_commands.checks.has_role(ADMIN_ROLE)
async def open_scrims(interaction: discord.Interaction):
    scrims["open"] = True
    scrims["teams"] = []
    save()
    await interaction.response.send_message("✅ Registration OPEN")

# Close registration
@bot.tree.command(name="close")
@app_commands.checks.has_role(ADMIN_ROLE)
async def close_scrims(interaction: discord.Interaction):
    scrims["open"] = False
    save()
    await interaction.response.send_message("❌ Registration CLOSED")

# Register team
@bot.tree.command(name="register")
async def register(interaction: discord.Interaction, team_name: str):
    if not scrims["open"]:
        await interaction.response.send_message("❌ Registration closed")
        return
    if team_name in scrims["teams"]:
        await interaction.response.send_message("⚠️ Team already registered")
        return
    scrims["teams"].append(team_name)
    slot = len(scrims["teams"])
    save()
    await interaction.response.send_message(f"✅ {team_name} registered | Slot {slot}")

# List slots
@bot.tree.command(name="slots")
async def slots(interaction: discord.Interaction):
    if not scrims["teams"]:
        await interaction.response.send_message("No teams registered")
        return
    msg = "**📋 SLOT LIST**\n"
    for i, t in enumerate(scrims["teams"], 1):
        msg += f"{i}. {t}\n"
    await interaction.response.send_message(msg)

# Record points
@bot.tree.command(name="points")
@app_commands.checks.has_role(ADMIN_ROLE)
async def points(interaction: discord.Interaction, team: str, position: int, kills: int):
    placement = POINTS_TABLE.get(position, 0)
    total = placement + kills
    await interaction.response.send_message(
        f"🏆 {team} Results\nPlacement: {placement}\nKills: {kills}\nTotal: {total}"
    )
# ------------------------------------------------------

# Run bot
bot.run(TOKEN)
