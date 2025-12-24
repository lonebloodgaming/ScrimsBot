import discord
from discord.ext import commands
from discord import app_commands
import json
import os
from config import TOKEN, ADMIN_ROLE, POINTS_TABLE

from flask import Flask
from threading import Thread

app = Flask("")

@app.route("/")
def home():
    return "Bot is running"

def run():
    app.run(host="0.0.0.0", port=8080)

Thread(target=run).start()

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

scrims = {
    "open": False,
    "teams": []
}

DATA_FILE = "data/scrims.json"

def save():
    with open(DATA_FILE, "w") as f:
        json.dump(scrims, f)

def load():
    global scrims
    try:
        with open(DATA_FILE) as f:
            scrims = json.load(f)
    except:
        save()

@bot.event
async def on_ready():
    load()
    await bot.tree.sync()
    print("Scrims bot ready")

@bot.tree.command(name="open")
@app_commands.checks.has_role(ADMIN_ROLE)
async def open_scrims(interaction: discord.Interaction):
    scrims["open"] = True
    scrims["teams"] = []
    save()
    await interaction.response.send_message("✅ Registration OPEN")

@bot.tree.command(name="close")
@app_commands.checks.has_role(ADMIN_ROLE)
async def close_scrims(interaction: discord.Interaction):
    scrims["open"] = False
    save()
    await interaction.response.send_message("❌ Registration CLOSED")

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

@bot.tree.command(name="slots")
async def slots(interaction: discord.Interaction):
    if not scrims["teams"]:
        await interaction.response.send_message("No teams registered")
        return
    msg = "**📋 SLOT LIST**\n"
    for i, t in enumerate(scrims["teams"], 1):
        msg += f"{i}. {t}\n"
    await interaction.response.send_message(msg)

@bot.tree.command(name="points")
@app_commands.checks.has_role(ADMIN_ROLE)
async def points(interaction: discord.Interaction, team: str, position: int, kills: int):
    placement = POINTS_TABLE.get(position, 0)
    total = placement + kills
    await interaction.response.send_message(f"🏆 {team} Results\nPlacement: {placement}\nKills: {kills}\nTotal: {total}")

bot.run(TOKEN)
