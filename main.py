import discord
import asyncio
import datetime
import json
import os
import emoji
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)
basic_user_data = {
  "bingo": "",
  "classics": "",
  "fantasy": "",
  "horror": "",
  "litfic": "",
  "mystery": "",
  "non-fic": "",
  "retelling": "",
  "romance": "",
  "sci-fi": "",
  "smut": "",
  "bingo_card": [
    [False, False, False, False, False],
    [False, False, False, False, False],
    [False, False, False, False, False],
    [False, False, False, False, False],
    [False, False, False, False, False]
  ],
  "classics_card": [
    [False, False, False],
    [False, False, False],
    [False, False, False]
  ],
  "fantasy_card": [
    [False, False, False],
    [False, False, False],
    [False, False, False]
  ],
  "horror_card": [
    [False, False, False],
    [False, False, False],
    [False, False, False]
  ],
  "litfic_card": [
    [False, False, False],
    [False, False, False],
    [False, False, False]
  ],
  "mystery_card": [
    [False, False, False],
    [False, False, False],
    [False, False, False]
  ],
  "non-fic_card": [
    [False, False, False],
    [False, False, False],
    [False, False, False]
  ],
  "retelling_card": [
    [False, False, False],
    [False, False, False],
    [False, False, False]
  ],
  "romance_card": [
    [False, False, False],
    [False, False, False],
    [False, False, False]
  ],
  "sci-fi_card": [
    [False, False, False],
    [False, False, False],
    [False, False, False]
  ],
  "smut_card": [
    [False, False, False],
    [False, False, False],
    [False, False, False]
  ],
  "book_list": []
}
genre_list = ["classics", "fantasy", "horror", "litfic", "mystery", "non-fic", "retelling", "romance", "sci-fi", "smut"]

genre_emojis = {
  "classics": "\N{Classical Building}",
  "fantasy": "\N{Crystal Ball}",
  "horror": "\N{Ghost}",
  "litfic": "\N{Fire}",
  "mystery": "\N{Bust in Silhouette}",
  "non_fic": "\N{Rocket}",
  "retelling": "\N{Fairy}",
  "romance": "\N{Anatomical Heart}",
  "sci_fi": "\N{Alien Monster}",
  "smut": "\N{Peach}"
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, 'data'))

def load_data(file_name: str):
  file_path = os.path.join(DATA_DIR, file_name)
  try:
    with open(file_path, 'r') as f:
      data = json.load(f)
  except FileNotFoundError:
    data = {}
  return data

def save_data(file_name: str, data):
  file_path = os.path.join(DATA_DIR, file_name)
  with open(file_path, 'w') as f:
    json.dump(data, f, indent=4)

async def saves_bingo(ctx, data, bingo_type, file_name):
  now = datetime.datetime.now().strftime("%m/%d/%Y, %H:%M:%S")
  if bingo_type == "bingo":
    name = "bingo"
  else:
    name = bingo_type + " bingo"
  if data != {} and data[bingo_type] != "":
    await ctx.send(f"It seems you already had {name}")
  else :
    data = basic_user_data
    data[bingo_type] = now
    save_data(file_name, data)
    await ctx.send(f"Congrats on your {name} !")

@bot.event
async def on_ready():
  print("Bot is online")

@bot.command()
async def hello(ctx):
  await ctx.reply("Say hello")

  def check(msg):
    return msg.author == ctx.author and msg.channel == ctx.channel
  
  try:
    msg = await bot.wait_for('message', check=check, timeout=15)

    if msg.content.lower() == "hello":
      await ctx.send("Hello back")
    else:
      await ctx.send("Can't believe you didn't say hello :(")

  except asyncio.TimeoutError:
    await ctx.send("You didn't respond in time")

@bot.command(help="Declare you've made a bingo in the main bingo card")
async def bingo(ctx):
  author = ctx.author.name
  file_name = author + ".json"
  author_data = load_data(file_name)
  await saves_bingo(ctx, author_data, "bingo", file_name)

@bot.command(help="Declare you've made a bingo in a genre bingo card")
async def genrebingo(ctx, genre=""):
  author = ctx.author.name
  file_name = author + ".json"
  author_data = load_data(file_name)
  if genre not in genre_list:
    genre = ""
    pick_genre_message_content = "What genre did you get bingo on ? React to this message to tell me :\n"
    for key in genre_emojis:
      pick_genre_message_content += genre_emojis[key] + " : " + key + "\n"
    pick_genre_message = await ctx.send(pick_genre_message_content)
    for key in genre_emojis:
      await pick_genre_message.add_reaction(genre_emojis[key])

    def check(reaction, user):
      return user == ctx.author
    reaction = await bot.wait_for("reaction_add", check=check)
    emoji_reaction = reaction[0]

    for key in genre_emojis:
      if genre_emojis[key] == str(emoji_reaction):
        genre = key

    if genre != "":
      await saves_bingo(ctx, author_data, genre, file_name)
    else:
      await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")
  else:
    await saves_bingo(ctx, author_data, genre, file_name)



bot.run("MTQ0NTkxMjIxMTQ4OTk0Nzc4Mw.GchrPr.3XR_gFHDXN62pVk6uD7U7WopSAilIUneQPT0YY")