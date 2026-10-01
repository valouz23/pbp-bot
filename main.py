import discord
import os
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
  "Genre Bingo Board",
  "Bot Conversing",
  "Main",
  "Classics",
  "Romance",
  "Mystery",
  "LitFic",
  "Retellings",
  "NonFic",
  "Non Fiction",
  "SciFi",
  "Horror",
  "Fantasy",
  "Smut",
  "Covers",
  "bot-chat"
]

def validateGenre(genre_str):
  genre_str = genre_str.lower()
  if genre_str == "":
    return ""
  if genre_str == "sci-fi" or genre_str == "scifi" or genre_str == "sciencefiction" or genre_str == "science fiction":
    return "sci-fi"
  if genre_str == "lit-fic" or genre_str == "litfic" or genre_str == "literaryfiction" or genre_str == "literary fiction":
    return "litfic"
  if genre_str == "non-fic" or genre_str == "nonfic" or genre_str == "nonfiction" or genre_str == "non fiction":
    return "non-fic"
  for item in genre_names:
    if (genre_str in item) or (item in genre_str):
      return item
  return ""

def getGenreFromChannel(ctx):
  channel_name = str(ctx.channel).lower()
  genre = validateGenre(channel_name)
  return genre

def channelIsNotOkay(ctx):
  channel_name = str(ctx.channel)
  for item in approved_channel_names:
    if item in channel_name:
      return False
  return(True)

@bot.event
async def on_ready():
  print("Bot is online")

@bot.event
async def on_message(message):
  if ("bot-chat" in str(message.channel) or "Bot Conversing" in str(message.channel)) and 'bingobot' not in str(message.author).lower():
    mes = message.content.lower()
    if (('thank' in mes) or ('thx' in mes)) and 'bot' in mes:
      await IH.respondToThankYou(message.channel, message.author)
    if 'hello' in mes:
      gif = GH.getRandomHelloGif()
      GH.addHello(message.author)
      await message.channel.send(gif['url'])
  await bot.process_commands(message)

# @bot.event
# async def on_member_join(ctx, member):
#   await IH.welcomeNewUser(ctx, member)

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

@bot.command(help="Get reading suggestions based on the boards", aliases=["s"])
async def suggest(ctx, genre_str=commands.parameter(default="", description="You can specify the genre in which you got bingo")):
  if channelIsNotOkay(ctx):
    return
  try:
    genre = getGenreFromChannel(ctx)
    if genre == "" and genre_str != "":
      genre = validateGenre(genre_str)
    lists_res = GH.getSuggestions(genre)
    if genre != "":
      prompt_list = lists_res[genre]
      if len(prompt_list) == 0:
        await ctx.send(f"  There aren't any lists or quests related to the __{genre}__ board... That I know of...")
      else:
        message = f"Here are the pb lists and quests related to the __{genre}__ board :\n\n"
        for prompt in prompt_list:
          message += f"- **{prompt['description']}** : <{prompt['lists']}>\n"
        await ctx.send(message)
    else:
      await IH.printSuggestionList(ctx, lists_res)
  except Exception as e:
    print(e)
    message = await IH.getErrorMessage(ctx)
    await ctx.send(message)

# @bot.command(help="Get the users that got bingo and fullcard", aliases=['hof', 'h'])
# async def halloffame(ctx, genre_str=commands.parameter(default="", description="You can specify the genre")):
#   if channelIsNotOkay(ctx):
#     return
#   try:
#     genre = getGenreFromChannel(ctx)
#     if genre == "" and genre_str != "":
#       genre = validateGenre(genre_str)
#     fame_res = GH.getHallOfFame(genre)
#     await IH.printHallOfFame(ctx, fame_res)
#   except Exception as e:
#     print(e)
#     message = await IH.getErrorMessage(ctx)
#     await ctx.send(message)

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
      if badge != None:
        await IH.bingoMessage(ctx, badge, False)
        await IH.checkParticipation(ctx)
      else:
        await IH.alreadyDid(ctx)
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
      if badge != None:
        await IH.bingoMessage(ctx, badge, True)
      else:
        await IH.alreadyDid(ctx)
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
    await GH.checkNbBooksRead(ctx, ctx.author.name, pbname)
  except Exception as e:
    print(e)
    message = await IH.getErrorMessage(ctx)
    await ctx.send(message)

@bot.command(help="Get a pdf with my pb library", aliases=["l", "lib"])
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
  except Exception as e:
    print(e)
    message = await IH.getErrorMessage(ctx)
    await ctx.send(message)

@bot.command(help="Get my pb posts in a pdf format", aliases=["pos", "po"])
async def posts(ctx, pb_name=commands.parameter(default="", description="If you're using it for the first time, you need to give your PB username after the command name. Make sure to include Caps and everything")):
  if channelIsNotOkay(ctx):
    return
  try:
    await ctx.send(f"Okay **{ctx.author.name}**, hold on, this will take some time.")
    filename = await GH.getMyPosts(ctx.author.name, pb_name)
    if filename == "":
      await ctx.send(f"Sorry **{ctx.author.name}**, I need a valid pb username. Make sure you took cap letters into account.")
    else:
      await ctx.send("Here is your pdf with the current pb posts !!")
      await ctx.send(file=discord.File(filename))
  except Exception as e:
    print(e)
    message = await IH.getErrorMessage(ctx)
    await ctx.send(message)

@bot.command(help="Get my pb lists in a pdf format", aliases=["lis"])
async def lists(ctx, pb_name=commands.parameter(default="", description="If you're using it for the first time, you need to give your PB username after the command name. Make sure to include Caps and everything")):
  if channelIsNotOkay(ctx):
    return
  try:
    await ctx.send(f"Okay **{ctx.author.name}**, hold on, this will take some time.")
    filename = await GH.getMyLists(ctx.author.name, pb_name)
    if filename == "":
      await ctx.send(f"Sorry **{ctx.author.name}**, I need a valid pb username. Make sure you took cap letters into account.")
    else:
      await ctx.send("Here is your pdf with the current pb lists !!")
      await ctx.send(file=discord.File(filename))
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
    await GH.giveJulyBadge()
    await ctx.send("Done")
  except Exception as e:
    print(e)
    await ctx.send(f"Something went wronf admin")

token = os.environ['TOKEN']
bot.run(token)