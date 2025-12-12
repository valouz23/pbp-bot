import discord
import asyncio
import datetime
import json
import os
import emoji
import time
import math
from discord.ext import commands
from GameHandler import GameHandler

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

datetime_format = "%m/%d/%Y, %H:%M:%S"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, 'data'))

GH = GameHandler()

@bot.event
async def on_ready():
  print("Bot is online")

@bot.command(help="Say hello to bot")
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
  message = GH.save_bingo(ctx.author.name, "main")
  await ctx.send(message)

@bot.command(help="Cancel the bingo you've declared, shortcut $cb", aliases=["cb"])
async def cancelbingo(ctx):
  message = GH.cancel_bingo(ctx.author.name, "main")
  await ctx.send(message)

@bot.command(help="Declare you've made a bingo in a genre bingo card, shortcut $gb", aliases=["gb"])
async def genrebingo(ctx, genre=""):
  if genre not in GH.genres:
    genre = await GH.ask_genre(ctx, bot)
  if genre == "":
      await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")
  else:
    message = GH.save_bingo(ctx.author.name, genre)
    await ctx.send(message)

@bot.command(help="Cancel the genre bingo you've declared, shortcut $cgb", aliases=["cgb"])
async def cancelgenrebingo(ctx, genre=""):
  if genre not in GH.genres:
    genre = await GH.ask_genre(ctx, bot)
  if genre == "":
      await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")
  else:
    message = GH.cancel_bingo(ctx.author.name, genre)
    await ctx.send(message)

@bot.command(help="Check a bingo box, shortcut !c", aliases=["c"])
async def checkbox(ctx, bingo_type=""):
  if (bingo_type != "main") and (bingo_type not in GH.genres):
    is_main = await GH.ask_main_or_genre(ctx, bot)
    if is_main:
      bingo_type = "main"
    else:
      bingo_type = await GH.ask_genre(ctx, bot)
  if (bingo_type == "main") or (bingo_type in GH.genres):
    prompt_nb = await GH.ask_which_prompt(ctx, bot, bingo_type)
    if prompt_nb == None:
      await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")
    else:
      message = GH.validate_prompt(ctx.author.name, bingo_type, prompt_nb)
      await ctx.send(message)
  else:
    await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")

@bot.command(help="Uncheck a bingo box, shortcut $u", aliases=["u"])
async def uncheckbox(ctx, bingo_type=""):
  if (bingo_type != "main") and (bingo_type not in GH.genres):
    is_main = await GH.ask_main_or_genre(ctx, bot)
    if is_main:
      bingo_type = "main"
    else:
      bingo_type = await GH.ask_genre(ctx, bot)
  if (bingo_type == "main") or (bingo_type in GH.genres):
    prompt_nb = await GH.ask_which_prompt(ctx, bot, bingo_type)
    if prompt_nb == None:
      await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")
    else:
      message = GH.cancel_prompt(ctx.author.name, bingo_type, prompt_nb)
      await ctx.send(message)
  else:
    await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")

@bot.command(help="Get infos (related to bingo only) on a user, shortcut $i", aliases=["i"])
async def info(ctx, user: discord.Member=None):
  if user == None:
    user = ctx.author.name
  username = str(user)
  badges = GH.get_badges(username)
  message_content = f"Here are the badges won by {username} :\n"
  for badge in badges:
    message_content += f" {badge} "
  message_content += f"\n\n If you want more infos specific to bingo cards use $cardinfos. If you want infos on books read, use $books"
  await ctx.send(message_content)

@bot.command(help="Get infos (related to bingo only) on a user, shortcut $i", aliases=["ci"])
async def cardinfo(ctx, user: discord.Member=None):
  if user == None:
    user = ctx.author.name
  username = str(user)
  is_main = await GH.ask_main_or_genre(ctx, bot)
  if is_main:
    bingo_type = "main"
  else:
    bingo_type = await GH.ask_genre(ctx, bot)
  if bingo_type != "":
    message = GH.get_card_info(username, bingo_type)
    await ctx.send(message)


# @bot.command(help="Say you've finished a book")
# async def read(ctx, *args):
#   title = ' '.join(args)
#   author = ctx.author.name
#   file_name = author + ".json"
#   author_data = load_data(file_name)
#   if author_data == {}:
#     author_data = basic_user_data
#   bot_message = save_book(ctx, author_data, title, file_name)
#   await ctx.send(bot_message)

# @bot.command(help="Get books you have read")
# async def books(ctx, user: discord.Member=None):
#   if user == None:
#     user = ctx.author.name
#   user_name = str(user)
#   file_name = user_name + ".json"
#   author_data = load_data(file_name)
#   if author_data == {}:
#     await ctx.send(f"It seems this person either isn't on the server, or have not participated in the bingo yet.")
#   else:
#     response_message = f"\nHere is the list of books {user} has read this year :\n"
#     for book in author_data["book_list"]:
#       response_message += f"- {book}\n"
    
#     await ctx.send(response_message)


# @bot.command(help="Get the rules of the 2026 bingo, shortcut $r", aliases=["r"])
# async def rules(ctx):
#   message = "This bingo challenge is meant to be played all through 2026.\n"
#   message += "- There are multiple bingo cards that you can complete, available in the 'bingo-2026' channel, and there is a thread for each card. There is a main bingo card with 25 prompts that are general goals for the year, and 10 mini bingo cards that are genre specific.\n"
#   message += "- You can choose to do any of the cards, or not do any of course, you do you. Some of the prompts from the main card are related to the mini bingo cards though, so keep that in mind.\n"
#   message += "- You can use a book to check multiple boxes of course, and there is even a special prize for the user(s) who checks the most boxes (all cards mixed) with only one book.\n"
#   message += "- Speaking of special prizes, we have prepared a mini list of achievements you can try to get all through this bingo, the most obvious ones being, be the first to get a bingo, and be the first to complete a card fully.\n"
#   message += "- Finally, there is this bot that has been created, to help you keep track of chere you're at in the bingo. It does not know much, but you can tell it about the boxes you've checked, and ask it about chere you're at on your bingo, and where other people are at too. If you don't know how to use it, just type '!help' in the channel, and it will tell you what it can do. If it's still unclear, or if it does not work correctly, you can always ask valouz, she's responsible for it.\n"
#   message += "Hope this helped. Have a nice bingo !"
#   await ctx.send(message)


bot.run("MTQ0NTkxMjIxMTQ4OTk0Nzc4Mw.GchrPr.3XR_gFHDXN62pVk6uD7U7WopSAilIUneQPT0YY")