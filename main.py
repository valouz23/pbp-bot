import discord
import os
import time
from discord.ext import commands
from GameHandler import GameHandler
from InterfaceHandler import InterfaceHandler
from Scraper import Scraper
from data.DataHandler import DataHandler

exec(open("env.py").read())

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

GH = GameHandler()
IH = InterfaceHandler(bot)
DH = DataHandler()
Scraper = Scraper()

genre_names = []
for item in GH.genres:
  genre_names.append(item["name"])

def validate_genre(genre_str):
  genre_str = genre_str.lower()
  if genre_str == "sci-fi" or genre_str == "scifi" or genre_str == "sciencefiction":
    return "sci-fi"
  if genre_str == "lit-fic" or genre_str == "litfic" or genre_str == "literaryfiction":
    return "litfic"
  if genre_str == "non-fic" or genre_str == "nonfic" or genre_str == "nonfiction":
    return "non-fic"
  if genre_str == "":
    return ""
  for item in genre_names:
    if genre_str in item:
      return item
  return ""

def get_genre_from_channel(ctx):
  channel_name = str(ctx.channel)
  match channel_name:
    case "Main PB Board":
      return "main"
    case "Classics Genre Bingo Board":
      return "classics"
    case "Fantasy Genre Bingo Board":
      return "fantasy"
    case "Horror Genre Bingo Board":
      return "horror"
    case "Litfic Genre Bingo Board":
      return "litfic"
    case "Mystery Genre Bingo Board":
      return "mystery"
    case "Non-Fic Genre Bingo Board":
      return "non-fic"
    case "Retellings Genre Bingo Board":
      return "retellings"
    case "Romance Genre Bingo Board":
      return "romance"
    case "Sci-Fi Genre Bingo Board":
      return "sci-fi"
    case "Smut Genre Bingo Board":
      return "smut"
    case _:
      return ""


@bot.event
async def on_ready():
  print("Bot is online")

@bot.command(help="Only for goosie ;)")
async def goosie(ctx, user: discord.Member=None):
  if IH.channel_is_not_okay(ctx):
    return
  await IH.validate_goosie(ctx, user)

## infos
@bot.command(help="Get explanation on what badge is what", aliases=["ba"])
async def badges(ctx):
  if IH.channel_is_not_okay(ctx):
    return
  await IH.print_item_list(ctx, "badge")

@bot.command(help="Get bingo infos on a user", aliases=["i"])
async def info(ctx, user: discord.Member=commands.parameter(default=None, description="You can tag the user you want infos on. Default is you")):
  if IH.channel_is_not_okay(ctx):
    return
  if user == None:
    user = ctx.author
  await IH.show_user_badges(ctx, user)

@bot.command(help="Get bingo card infos of a user", aliases=["ci", "ca"])
async def cardinfo(ctx, user: discord.Member=commands.parameter(default=None, description="You can tag the user you want infos on. Default is you")):
  if IH.channel_is_not_okay(ctx):
    return
  if user == None:
    user = ctx.author
  genre = get_genre_from_channel(ctx)
  if genre != "":
    await IH.show_user_board_info(ctx, user, genre)
  else:
    await IH.determine_genre(ctx, "show_board", user)

@bot.command(help="Get books a user has read", aliases=["bo"])
async def books(ctx, user: discord.Member=commands.parameter(default=None, description="You can tag the user you want books of. Default is you")):
  if IH.channel_is_not_okay(ctx):
    return
  if user == None:
    user = ctx.author
  await IH.print_item_list(ctx, "book", user)


## Board actions
@bot.command(help="Declare you've made a bingo")
async def bingo(ctx, genre_str=commands.parameter(default="", description="You can specify the genre in which you got bingo")):
  if IH.channel_is_not_okay(ctx):
    return
  try:
    genre = get_genre_from_channel(ctx)
    if genre == "" and genre_str != "":
      genre = validate_genre(genre_str)
    if genre == "":
      genre = await IH.determine_genre(ctx)
    if genre != "":
      badge = GH.save_bingo(ctx.author, genre)
      if badge != "":
        await IH.bingo_message(ctx, badge, False)
        await IH.check_participation(ctx)
  except Exception as e:
    print(e)
    message = await IH.get_error_message(ctx)
    await ctx.send(message)

@bot.command(help="Cancel the bingo you've declared", aliases=["cb"])
async def cancelbingo(ctx, genre_str=commands.parameter(default="", description="You can specify the genre in which you want to cancel bingo")):
  if IH.channel_is_not_okay(ctx):
    return
  try:
    genre = get_genre_from_channel(ctx)
    if genre == "" and genre_str != "":
      genre = validate_genre(genre_str)
    if genre == "":
      genre = await IH.determine_genre(ctx)
    if genre != "":
      badge = GH.cancel_bingo(ctx.author, genre)
      if badge != "":
        await IH.bingo_message(ctx, badge, True)
  except Exception as e:
    print(e)
    message = await IH.get_error_message(ctx)
    await ctx.send(message)

@bot.command(help="Tick a bingo box", aliases=["t", "check"])
async def tick(ctx, genre_str=commands.parameter(default="", description="You can specify the genre in which you want to tick a box")):
  if IH.channel_is_not_okay(ctx):
    return
  try:
    genre = get_genre_from_channel(ctx)
    if genre == "" and genre_str != "":
      genre = validate_genre(genre_str)
    if genre == "":
      genre = await IH.determine_genre(ctx)
    if genre != "":
      await IH.check_prompt_answer(ctx, genre, False)
  except Exception as e:
    print(e)
    message = await IH.get_error_message(ctx)
    await ctx.send(message)

@bot.command(help="Untick bingo box", aliases=["u"])
async def untick(ctx, genre_str=commands.parameter(default="", description="You can specify the genre in which you want to untick a box")):
  if IH.channel_is_not_okay(ctx):
    return
  try:
    genre = get_genre_from_channel(ctx)
    if genre == "" and genre_str != "":
      genre = validate_genre(genre_str)
    if genre == "":
      genre = await IH.determine_genre(ctx)
    if genre != "":
      await IH.check_prompt_answer(ctx, genre, True)
  except Exception as e:
    print(e)
    message = await IH.get_error_message(ctx)
    await ctx.send(message)


##Scraping
@bot.command(help="Import your reading progress from PB.", aliases=["p", "import", "pi", "pb"])
async def pbimport(ctx, pbname=commands.parameter(default="", description="If you're using it for the first time, you need to give your PB username after the command name. Make sure to include Caps and everything")): 
  if IH.channel_is_not_okay(ctx):
    return
  await IH.handle_importing_book_data(ctx, pbname)

@bot.command(help="Get a pdf with my pb library", aliases=["l"])
async def library(ctx, pb_name=commands.parameter(default="", description="If you're using it for the first time, you need to give your PB username after the command name. Make sure to include Caps and everything")):
  if IH.channel_is_not_okay(ctx):
    return
  try:
    await ctx.send(f"Okay **{ctx.author.name}**, hold on, this will take some time.")
    filename = await GH.get_library(ctx.author.name, pb_name)
    if filename == "":
      await ctx.send(f"Sorry **{ctx.author.name}**, I need a valid pb username. Make sure you took cap letters into account.")
    else:
      await ctx.send("Here is your pdf with the current state of your pb library !!")
      await ctx.send(file=discord.File(filename))
      await GH.save_user_points(ctx.author.name, pb_name)
  except Exception as e:
    print(e)
    message = await IH.get_error_message(ctx)
    await ctx.send(message)

@bot.command(help="admin stuff, don't mind it", aliases=["z"])
async def zadmin(ctx):
  if IH.channel_is_not_okay(ctx):
    return
  try:
    if ctx.author.name != "valouzpepouze":
      await ctx.send("You're not an admin")
      return
    await ctx.send('okay hold on')
    await GH.update_pb_lists_content()
    await ctx.send("Done")
  except Exception as e:
    print(e)
    await ctx.send(f"Something went wronf admin")

token = os.environ['TOKEN']
bot.run(token)