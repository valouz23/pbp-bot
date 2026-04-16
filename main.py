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

approved_channel_names = [
  "Main PB Board",
  "Romance Genre Bingo Board",
  "Mystery Genre Bingo Board",
  "Litfic Genre Bingo Board",
  "Retellings Genre Bingo Board",
  "Classics Genre Bingo Board",
  "Non-Fic Genre Bingo Board",
  "Sci-Fi Genre Bingo Board",
  "Horror Genre Bingo Board",
  "Fantasy Genre Bingo Board",
  "Smut Genre Bingo Board",
  "Bot Conversing",
  "bingo-chat",
  "Main",
  "Classics",
  "Romance",
  "Mystery",
  "LitFic",
  "Retellings",
  "NonFic",
  "SciFi",
  "Horror",
  "Fantasy",
  "Smut",
]


def validateGenre(genre_str):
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

def getGenreFromChannel(ctx):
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

def channelIsNotOkay(ctx):
  return(str(ctx.channel) not in approved_channel_names)
  

@bot.event
async def on_ready():
  print("Bot is online")

@bot.command(help="Only for goosie ;)")
async def goosie(ctx, user: discord.Member=None):
  if channelIsNotOkay(ctx):
    return
  await IH.validateGoosie(ctx, user)

## infos
@bot.command(help="Get explanation on what badge is what", aliases=["ba", "badge"])
async def badges(ctx):
  if channelIsNotOkay(ctx):
    return
  await IH.printItemList(ctx, "badge")

@bot.command(help="Get bingo infos on a user", aliases=["i", "infos"])
async def info(ctx, user: discord.Member=commands.parameter(default=None, description="You can tag the user you want infos on. Default is you")):
  if channelIsNotOkay(ctx):
    return
  if user == None:
    user = ctx.author
  await IH.showUserBadges(ctx, user)

@bot.command(help="Get bingo board info of a user", aliases=["bi", "cardinfo", "ci", "board", "boards"])
async def boardinfo(ctx, user: discord.Member=commands.parameter(default=None, description="You can tag the user you want infos on. Default is you")):
  if channelIsNotOkay(ctx):
    return
  if user == None:
    user = ctx.author
  genre = getGenreFromChannel(ctx)
  if genre != "":
    await IH.showUserBoardInfo(ctx, user, genre)
  else:
    await IH.determineGenre(ctx, "show_board", user)

@bot.command(help="Get books a user has read", aliases=["bo", "book"])
async def books(ctx, user: discord.Member=commands.parameter(default=None, description="You can tag the user you want books of. Default is you")):
  if channelIsNotOkay(ctx):
    return
  if user == None:
    user = ctx.author
  await IH.printItemList(ctx, "book", user)


## Board actions
@bot.command(help="Declare you've made a bingo")
async def bingo(ctx, genre_str=commands.parameter(default="", description="You can specify the genre in which you got bingo")):
  if channelIsNotOkay(ctx):
    return
  try:
    genre = getGenreFromChannel(ctx)
    if genre == "" and genre_str != "":
      genre = validateGenre(genre_str)
    if genre == "":
      genre = await IH.determineGenre(ctx, delete_message=False)
    if genre != "":
      badge = GH.saveBingo(ctx.author, genre)
      if badge != "":
        await IH.bingoMessage(ctx, badge, False)
        await IH.checkParticipation(ctx)
  except Exception as e:
    print(e)
    message = await IH.getErrorMessage(ctx)
    await ctx.send(message)

@bot.command(help="Cancel the bingo you've declared", aliases=["cb", "ca"])
async def cancelbingo(ctx, genre_str=commands.parameter(default="", description="You can specify the genre in which you want to cancel bingo")):
  if channelIsNotOkay(ctx):
    return
  try:
    genre = getGenreFromChannel(ctx)
    if genre == "" and genre_str != "":
      genre = validateGenre(genre_str)
    if genre == "":
      genre = await IH.determineGenre(ctx, delete_message=False)
    if genre != "":
      badge = GH.cancelBingo(ctx.author, genre)
      if badge != "":
        await IH.bingoMessage(ctx, badge, True)
  except Exception as e:
    print(e)
    message = await IH.getErrorMessage(ctx)
    await ctx.send(message)

@bot.command(help="Tick bingo boxes", aliases=["t"])
async def tick(ctx, genre_str=commands.parameter(default="", description="You can specify the genre in which you want to tick a box")):
  if channelIsNotOkay(ctx):
    return
  try:
    genre = getGenreFromChannel(ctx)
    if genre == "" and genre_str != "":
      genre = validateGenre(genre_str)
    if genre == "":
      genre = await IH.determineGenre(ctx, delete_message=True)
    if genre != "":
      await IH.checkPromptAnswer(ctx, genre, False)
  except Exception as e:
    print(e)
    message = await IH.getErrorMessage(ctx)
    await ctx.send(message)

@bot.command(help="Untick bingo boxes", aliases=["u"])
async def untick(ctx, genre_str=commands.parameter(default="", description="You can specify the genre in which you want to untick a box")):
  if channelIsNotOkay(ctx):
    return
  try:
    genre = getGenreFromChannel(ctx)
    if genre == "" and genre_str != "":
      genre = validateGenre(genre_str)
    if genre == "":
      genre = await IH.determineGenre(ctx, delete_message=True)
    if genre != "":
      await IH.checkPromptAnswer(ctx, genre, True)
  except Exception as e:
    print(e)
    message = await IH.getErrorMessage(ctx)
    await ctx.send(message)


##Scraping
@bot.command(help="Import your reading progress from PB.", aliases=["p", "import", "pi", "pb"])
async def pbimport(ctx, pbname=commands.parameter(default="", description="If you're using it for the first time, you need to give your PB username after the command name. Make sure to include Caps and everything")): 
  if channelIsNotOkay(ctx):
    return
  try:
    await IH.handleImportingBookData(ctx, pbname)
  except Exception as e:
    print(e)
    message = await IH.getErrorMessage(ctx)
    await ctx.send(message)

@bot.command(help="Get a pdf with my pb library", aliases=["l"])
async def library(ctx, pb_name=commands.parameter(default="", description="If you're using it for the first time, you need to give your PB username after the command name. Make sure to include Caps and everything")):
  if channelIsNotOkay(ctx):
    return
  try:
    await ctx.send(f"Okay **{ctx.author.name}**, hold on, this will take some time.")
    filename = await GH.getLibrary(ctx.author.name, pb_name)
    if filename == "":
      await ctx.send(f"Sorry **{ctx.author.name}**, I need a valid pb username. Make sure you took cap letters into account.")
    else:
      await ctx.send("Here is your pdf with the current state of your pb library !!")
      await ctx.send(file=discord.File(filename))
      await GH.saveUserPoints(ctx.author.name, pb_name)
  except Exception as e:
    print(e)
    message = await IH.getErrorMessage(ctx)
    await ctx.send(message)

@bot.command(help="admin stuff, don't mind it", aliases=["z"])
async def zadmin(ctx):
  if channelIsNotOkay(ctx):
    return
  try:
    if ctx.author.name != "valouzpepouze":
      await ctx.send("You're not an admin")
      return
    await ctx.send('okay hold on')
    await GH.updatePbListsContent()
    await ctx.send("Done")
  except Exception as e:
    print(e)
    await ctx.send(f"Something went wronf admin")

token = os.environ['TOKEN']
bot.run(token)