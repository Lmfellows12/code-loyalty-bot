import os
import discord
from discord.ext import commands
import sqlite3

TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# DATABASE
conn = sqlite3.connect("points.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS points (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    score INTEGER
)
""")
conn.commit()

# POINTS
POINTS = {
    "solarplant": 10,
    "solarrepair": 5,
    "mushroom": 10,
    "plant": 5,
    "nourish": 5
}

# ADD POINTS
async def add_points(user, amount):

    cursor.execute(
        "SELECT score FROM points WHERE user_id = ?",
        (user.id,)
    )

    result = cursor.fetchone()

    if result:
        new_score = result[0] + amount

        cursor.execute(
            "UPDATE points SET score = ? WHERE user_id = ?",
            (new_score, user.id)
        )

    else:
        new_score = amount

        cursor.execute(
            "INSERT INTO points VALUES (?, ?, ?)",
            (user.id, str(user), amount)
        )

    conn.commit()

    return new_score

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user}")

# SOLAR PLANT
@bot.tree.command(name="solarplant", description="Plant a solar panel")
async def solarplant(interaction: discord.Interaction):

    score = await add_points(
        interaction.user,
        POINTS["solarplant"]
    )

    await interaction.response.send_message(
        f"☀️ +10 points added! Total: {score}"
    )

# SOLAR REPAIR
@bot.tree.command(name="solarrepair", description="Repair a solar panel")
async def solarrepair(interaction: discord.Interaction):

    score = await add_points(
        interaction.user,
        POINTS["solarrepair"]
    )

    await interaction.response.send_message(
        f"🔧 +5 points added! Total: {score}"
    )

# MUSHROOM
@bot.tree.command(name="mushroom", description="Plant mushrooms")
async def mushroom(interaction: discord.Interaction):

    score = await add_points(
        interaction.user,
        POINTS["mushroom"]
    )

    await interaction.response.send_message(
        f"🍄 +10 points added! Total: {score}"
    )

# PLANT
@bot.tree.command(name="plant", description="Plant crops")
async def plant(interaction: discord.Interaction):

    score = await add_points(
        interaction.user,
        POINTS["plant"]
    )

    await interaction.response.send_message(
        f"🌱 +5 points added! Total: {score}"
    )

# NOURISH
@bot.tree.command(name="nourish", description="Nourish crops")
async def nourish(interaction: discord.Interaction):

    score = await add_points(
        interaction.user,
        POINTS["nourish"]
    )

    await interaction.response.send_message(
        f"💧 +5 points added! Total: {score}"
    )

# LEADERBOARD
@bot.tree.command(name="leaderboard", description="View leaderboard")
async def leaderboard(interaction: discord.Interaction):

    cursor.execute(
        "SELECT username, score FROM points ORDER BY score DESC LIMIT 10"
    )

    rows = cursor.fetchall()

    message = "🏆 CODE LOYALTY WEEKLY LEADERBOARD 🏆\n\n"

    medals = ["🥇", "🥈", "🥉"]

    for index, row in enumerate(rows):

        medal = medals[index] if index < 3 else "🔹"

        message += f"{medal} {row[0]} — {row[1]} points\n"

    await interaction.response.send_message(message)

bot.run(TOKEN)