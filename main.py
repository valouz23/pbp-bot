import discord
import asyncio
import os
import time
import math
from discord.ext import commands
from GameHandler import GameHandler

exec(open("env.py").read())

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

next_emoji = "▶️"
prev_emoji = "◀️"

GH = GameHandler()
genre_names = []
for item in GH.genres:
  genre_names.append(item["name"])

channel_names = [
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
  "Bot Conversing"
]

def channel_is_not_okay(ctx):
  return(str(ctx.channel) not in channel_names)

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

async def wait_for_message(ctx):
  def check(msg):
    return msg.author == ctx.author
  msg = await bot.wait_for("message", check=check)
  return msg.content

async def wait_for_reaction(ctx):
  def check(reaction, user):
    return user == ctx.author
  reaction = await bot.wait_for("reaction_add", check=check)
  return reaction[0]

async def print_book_list(ctx, books, user_name):
  timeout = time.time() + 60 * 2
  page_nb = 1
  nb_books_per_page = 15
  nb_total_pages = max(math.ceil(len(books)/nb_books_per_page), 1)
  message = ""
  first_item = 0
  while time.time() < timeout:
    if page_nb == 0:
      page_nb = 15
    first_item = nb_books_per_page*(page_nb-1)
    last_item = first_item + nb_books_per_page
    if page_nb == nb_total_pages:
      last_item = len(books)
    books_in_page = books[first_item: last_item]

    message = await print_book_page(ctx, user_name, books_in_page, page_nb, nb_total_pages, message)
    def check(reaction, user):
      return user == ctx.author
    reaction = await bot.wait_for("reaction_add", check=check)
    emoji_reaction = str(reaction[0])
    
    if emoji_reaction == prev_emoji:
      page_nb -= 1
    else:
      if emoji_reaction == next_emoji:
        page_nb += 1
    page_nb = page_nb%nb_total_pages
    if page_nb == 0:
      page_nb = nb_total_pages
    await message.remove_reaction(next_emoji, ctx.author)
    await message.remove_reaction(prev_emoji, ctx.author)

async def print_badge_list(ctx, badges):
  timeout = time.time() + 60 * 2
  page_nb = 1
  nb_badges_per_page = 15
  nb_total_pages = max(math.ceil(len(badges)/nb_badges_per_page), 1)
  message = ""
  first_item = 0
  while time.time() < timeout:
    if page_nb == 0:
      page_nb = 15
    first_item = nb_badges_per_page*(page_nb-1)
    last_item = first_item + nb_badges_per_page
    if page_nb == nb_total_pages:
      last_item = len(badges)
    badges_in_page = badges[first_item: last_item]
    
    message = await print_badge_page(ctx, badges_in_page, page_nb, nb_total_pages, message)
    def check(reaction, user):
      return user == ctx.author
    reaction = await bot.wait_for("reaction_add", check=check)
    emoji_reaction = str(reaction[0])
    
    if emoji_reaction == prev_emoji:
      page_nb -= 1
    else:
      if emoji_reaction == next_emoji:
        page_nb += 1
    page_nb = page_nb%nb_total_pages
    if page_nb == 0:
      page_nb = nb_total_pages
    await message.remove_reaction(next_emoji, ctx.author)
    await message.remove_reaction(prev_emoji, ctx.author)

async def ask_genre(ctx):
  message_content = f"Okay {ctx.author.name} sooooo... What type are we talking about ? React with the corresponding emoji please :\n"
  for key in GH.genre_react_emojis:
    message_content += GH.genre_react_emojis[key] + " : " + key + "\n"
  pick_genre_message = await ctx.send(message_content)
  for key in GH.genre_react_emojis:
    await pick_genre_message.add_reaction(GH.genre_react_emojis[key])  

async def ask_which_prompt(ctx, genrename):
  if genrename == "main":
    nb_total_prompts = 25
  else:
    nb_total_prompts = 9
  message_content = f"Okay **{ctx.author.name}** sooooo... What prompt are we talking about ? Respond with the corresponding number please :\n"
  await ctx.send(message_content)
  lines = GH.get_card_info(ctx.author.name, genrename)
  for i in range(len(lines)):
    filename = f"./images/boards/stamped/{genrename}/{i+1}/{genrename}_{i+1}_{lines[i]}.png"
    await ctx.send(file=discord.File(filename))
  return nb_total_prompts

async def print_book_page(ctx, username, books, page_nb, nb_total_pages, old_message):
  message_content = f"Here is the list of books read by **{username}** so far this year :\n\n"
  for book in books:
    message_content += f"**{book.title}** by *{book.author}*\n"
  message_content += f"page {page_nb}/{nb_total_pages}"
  if old_message == "":
    message = await ctx.send(message_content)
  else:
    message = await old_message.edit(content=message_content)
  await message.add_reaction(prev_emoji)
  await message.add_reaction(next_emoji)
  
  return message

async def print_badge_page(ctx, badges, page_nb, nb_total_pages, old_message):
    message_content = f"Here is the badges descriptions :\n\n"
    for badge in badges:
      if badge.name != "goosie_coffee":
        message_content += f"{badge.discord_name} {badge.description}\n"
    message_content += f"page {page_nb}/{nb_total_pages}"
    if old_message == "":
      message = await ctx.send(message_content)
    else:
      message = await old_message.edit(content=message_content)
    await message.add_reaction(prev_emoji)
    await message.add_reaction(next_emoji)
    
    return message

@bot.event
async def on_ready():
  print("Bot is online")

@bot.command(help="Say hello to bot (useless)")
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

@bot.command(help="Only for goosie ;)")
async def goosie(ctx, user: discord.Member=None):
  if ctx.author.name != "seriousgoosie":
    await ctx.send(f"...You're not Goosie... <:eyes_sus:1451176065673203774>")
    return
  if user == None:
    await ctx.send("Goosie, you need to tag a user you know, how else will I know ?")
    return
  badge = GH.bought_goosie_coffee(user.name)
  await ctx.send(f"Congrats to {user} ! You've won the {badge.discord_name} badge, for buying goosie a :coffee:")

## infos
@bot.command(help="Get the rules of the 2026 bingo", aliases=["r"])
async def rules(ctx):
  if channel_is_not_okay(ctx):
    return
  message = "This bingo challenge is meant to be played all through 2026.\n"
  message += "- There are multiple bingo cards that you can complete, available in the 'bingo-2026' channel, and there is a thread for each card. There is a main bingo card with 25 prompts that are general goals for the year, and 10 mini bingo cards that are genre specific.\n"
  message += "- You can choose to do any of the cards, or not do any of course, you do you. Some of the prompts from the main card are related to the mini bingo cards though, so keep that in mind.\n"
  message += "- You can use one book to check multiple boxes of course, and there is even a special prize for the user(s) who checks the most boxes (all cards mixed) with only one book.\n"
  message += "- Speaking of special prizes, we have prepared a mini list of achievements you can try to get all through this bingo, the most obvious ones being, get a bingo, and complete a card fully. But we'll keep most of them a secret, as to not outshine the bingo cards. The point is for you to just enjoy your yearly readings, and sometimes you might get some special badges randomly, just for fun.\n"
  message += "- Finally, there is this bot that has been created, to help you keep track of where you're at in the bingo, of where other people are in their bingo, and distribute badges. If you don't know how to use it, just type '!help' in the channel, and it will tell you what it can do. If it's still unclear, or if it does not work correctly, you can always ask valouz, she's responsible for it.\n"
  message += "Hope this helped. Have a nice bingo !"
  await ctx.send(message)

@bot.command(help="Get explanation on what badge is what", aliases=["ba"])
async def badges(ctx):
  badges = GH.get_all_active_badges()
  message_content = "Here are the badges descriptions :\n"
  for badge in badges:
    if badge.name != "goosie_coffee":
      message_content += f"{badge.discord_name} {badge.description}\n"
  await print_badge_list(ctx, badges)

@bot.command(help="Get bingo infos on a user", aliases=["i"])
async def info(ctx, user: discord.Member=commands.parameter(default=None, description="You can tag the user you want infos on. Default is you")):
  if channel_is_not_okay(ctx):
    return
  if user == None:
    user = ctx.author.name
  user_name = str(user)
  (bingo_badges, special_badges) = GH.get_user_badges(user_name)
  message_content = f"Here are the bingo badges won by **{user_name}** :\n"
  for badge in bingo_badges:
    message_content += f" {badge.discord_name} "
  message_content += f"\n\nHere are their super special squirrel badges :\n"
  for badge in special_badges:
    message_content += f" {badge.discord_name} "
  message_content += f"\n\nIf you want more infos specific to bingo cards, use **!cardinfo**.\nIf you want infos on books read, use **!books**.\nIf you want explanations on the badges' significance, use **!badges**"
  await ctx.send(message_content)

@bot.command(help="Get bingo card infos of a user", aliases=["ci"])
async def cardinfo(ctx, user: discord.Member=commands.parameter(default=None, description="You can tag the user you want infos on. Default is you")):
  if channel_is_not_okay(ctx):
    return
  if user == None:
    user = ctx.author.name
  user_name = str(user)
  timeout = time.time() + 60*1
  stay = True
  genre = get_genre_from_channel(ctx)
  if genre == "":
    await ask_genre(ctx)
    while time.time() < timeout and stay:
      genre_emoji = await wait_for_reaction(ctx)
      for key in GH.genre_react_emojis:
        if GH.genre_react_emojis[key] == str(genre_emoji):
          genre = key
          stay = False
    if not stay:
      timeout = time.time() + 60*2
      await ctx.send(f"Here is the card info for {user_name} for the {genre} board :\n")
      lines = GH.get_card_info(user_name, genre)
      for i in range(len(lines)):
        filename = f"./images/boards/stamped/{genre}/{i+1}/{genre}_{i+1}_{lines[i]}.png"
        await ctx.send(file=discord.File(filename))
      def check(reaction, user):
        return user == ctx.author
      while time.time() < timeout :
        reaction = await bot.wait_for("reaction_add", check=check)
        emoji_reaction = str(reaction[0])
        genre = GH.check_genre_emoji(emoji_reaction)
        lines = GH.get_card_info(user_name, genre)
        for i in range(len(lines)):
          filename = f"./images/boards/stamped/{genre}/{i+1}/{genre}_{i+1}_{lines[i]}.png"
          await ctx.send(file=discord.File(filename))
  else:
    lines = GH.get_card_info(user_name, genre)
    for i in range(len(lines)):
      filename = f"./images/boards/stamped/{genre}/{i+1}/{genre}_{i+1}_{lines[i]}.png"
      await ctx.send(file=discord.File(filename))

@bot.command(help="Get books a user has read", aliases=["bo"])
async def books(ctx, user: discord.Member=commands.parameter(default=None, description="You can tag the user you want books of. Default is you")):
  if channel_is_not_okay(ctx):
    return
  if user == None:
    user = ctx.author.name
  user_name = str(user)
  books = GH.get_user_books(user_name)
  await print_book_list(ctx, books, user_name)

## Board actions
@bot.command(help="Declare you've made a bingo", aliases=["bi"])
async def bingo(ctx, genre=commands.parameter(default="", description="You can specify the genre in which you got bingo")):
  if channel_is_not_okay(ctx):
    return
  try:
    stay = False
    if genre not in genre_names or genre == "":
      genre = get_genre_from_channel(ctx)
      if genre == "":
        timeout = time.time() + 60*1
        stay = True
        await ask_genre(ctx)
        while time.time() < timeout and stay:
          genre_emoji = await wait_for_reaction(ctx)
          for key in GH.genre_react_emojis:
            if GH.genre_react_emojis[key] == str(genre_emoji):
              genre = key
              stay = False
    if not stay:
      message = GH.save_bingo(ctx.author.name, genre)
      await ctx.send(message)
      new_badge = GH.give_participation_badge(ctx.author.name)
      if new_badge:
        ctx.send(f"Congratulations **{ctx.author.name}**! You've won the participation badge for this quarter !")
  except Exception as e:
    print(e)
    await ctx.send(f"Sorry {ctx.author.name}, something went wrong with your bingo command, please try again. If the issue persists, contact Valouz.")

@bot.command(help="Cancel the bingo you've declared", aliases=["cb"])
async def cancelbingo(ctx, genre=commands.parameter(default="", description="You can specify the genre in which you want to cancel bingo")):
  if channel_is_not_okay(ctx):
    return
  try:
    stay = False
    if genre not in genre_names or genre == "":
      genre = get_genre_from_channel(ctx)
      if genre == "":
        timeout = time.time() + 60*1
        stay = True
        await ask_genre(ctx)
        while time.time() < timeout and stay:
          genre_emoji = await wait_for_reaction(ctx)
          for key in GH.genre_react_emojis:
            if GH.genre_react_emojis[key] == str(genre_emoji):
              genre = key
              stay = False
    if not stay:
      message = GH.cancel_bingo(ctx.author.name, genre)
      await ctx.send(message)
      GH.give_participation_badge(ctx.author.name)
  except Exception as e:
    print(e)
    await ctx.send(f"Sorry {ctx.author.name}, something went wrong with your cancelbingo command, please try again. If the issue persists, contact Valouz.")

@bot.command(help="Tick a bingo box", aliases=["t"])
async def tick(ctx, genre=commands.parameter(default="", description="You can specify the genre in which you want to tick a box")):
  if channel_is_not_okay(ctx):
    return
  try:
    stay = False
    if genre not in genre_names or genre == "":
      genre = get_genre_from_channel(ctx)
      if genre == "":
        timeout = time.time() + 60*1
        stay = True
        await ask_genre(ctx)
        while time.time() < timeout and stay:
          genre_emoji = await wait_for_reaction(ctx)
          for key in GH.genre_react_emojis:
            if GH.genre_react_emojis[key] == str(genre_emoji):
              genre = key
              stay = False
    if not stay:
      nb_total_prompts = await ask_which_prompt(ctx, genre)
      timeout = time.time() + 60*1
      stay = True
      while time.time() < timeout and stay:
        response_msg = await wait_for_message(ctx)
        prompt_nb = int(response_msg)
        if prompt_nb < 0 or prompt_nb > nb_total_prompts:
          await ctx.send("I'm sorry boo, I didn't get that. Please try again.")
        else:
          message = GH.validate_prompt(ctx.author.name, genre, prompt_nb)
          await ctx.send(message)
          await GH.check_every_genre_badge(ctx, ctx.author.name)
          await GH.check_card_full(ctx, ctx.author.name, genre)
          GH.give_participation_badge(ctx.author.name)
  except ValueError as v:
    print(v)
  except Exception as e:
    print(e)
    await ctx.send(f"Sorry {ctx.author.name}, something went wrong with your tickbox command, please try again. If the issue persists, contact Valouz.")

@bot.command(help="Untick bingo box", aliases=["u"])
async def untick(ctx, genre=commands.parameter(default="", description="You can specify the genre in which you want to untick a box")):
  try:
    if channel_is_not_okay(ctx):
      return
    stay = False
    if genre not in genre_names or genre == "":
      genre = get_genre_from_channel(ctx)
      if genre == "":
        timeout = time.time() + 60*1
        stay = True
        await ask_genre(ctx)
        while time.time() < timeout and stay:
          genre_emoji = await wait_for_reaction(ctx)
          for key in GH.genre_react_emojis:
            if GH.genre_react_emojis[key] == str(genre_emoji):
              genre = key
              stay = False
    if not stay:
      nb_total_prompts = await ask_which_prompt(ctx, genre)
      timeout = time.time() + 60*1
      stay = True
      while time.time() < timeout and stay:
        response_msg = await wait_for_message(ctx)
        prompt_nb = int(response_msg)
        if prompt_nb < 0 or prompt_nb > nb_total_prompts:
          await ctx.send("I'm sorry boo, I didn't get that. Please try again.")
        else:
          message = GH.cancel_prompt(ctx.author.name, genre, prompt_nb)
          await ctx.send(message)
          await GH.check_card_full(ctx, ctx.author.name, genre)
          await GH.check_every_genre_badge(ctx, ctx.author.name)
      GH.give_participation_badge(ctx.author.name)
  except ValueError as v:
    print(v)
  except Exception as e:
    print(e)
    await ctx.send(f"Sorry {ctx.author.name}, something went wrong with your untick command, please try again. If the issue persists, contact Valouz.")


##Scraping
@bot.command(help="Import your reading progress from PB", aliases=["p"])
async def pbimport(ctx, username=commands.parameter(default="", description="If you're using it for the first time, you need to give your PB username after the command name. Make sure to include Caps and everything")): 
  try:
    if channel_is_not_okay(ctx):
      return
    user_name = ctx.author.name
    await ctx.send(f"No problem **{user_name}** ! Don't fret, but this might take a few minutes. Especially if you've read a lot this year :smirk: ")
    res = await GH.import_books(user_name, username)
    await ctx.send(res[0])
    await GH.check_books_read_badge(ctx, user_name, len(res[1]))
    GH.give_participation_badge(user_name)
    await print_book_list(ctx, res[1], user_name)
  except Exception as e:
    print(e)
    await ctx.send(f"Sorry {ctx.author.name}, something went wrong with your pbimport command, please try again. If the issue persists, contact Valouz.")

@bot.command(help="Get a pdf with my pb library", aliases=["l"])
async def library(ctx, username=commands.parameter(default="", description="If you're using it for the first time, you need to give your PB username after the command name. Make sure to include Caps and everything")):
  try:
    await ctx.send(f"Okay **{ctx.author.name}**, hold on, this will take some time.")
    filename = await GH.get_library(ctx.author.name, username)
    if filename == "":
      await ctx.send(f"Sorry **{username}**, I need a valid pb username. Make sure you took cap letters into account.")
    else:
      await ctx.send("Here is your pdf with the current state of your pb library !!")
      await ctx.send(file=discord.File(filename))
  except Exception as e:
    print(e)
    await ctx.send(f"Sorry **{ctx.author.name}**, something went wrong with your pbimport command, please try again. If the issue persists, contact Valouz.")

@bot.command(help="admin stuff, don't mind it", aliases=["z"])
async def zadmin(ctx):
  try:
    if ctx.author.name != "valouzpepouze":
      await ctx.send("You're not an admin")
      return
    await GH.check_green_cover_badge()
    await ctx.send("Done")
  except Exception as e:
    print(e)
    await ctx.send(f"Something went wronf admin")

token = os.environ['TOKEN']
bot.run(token)