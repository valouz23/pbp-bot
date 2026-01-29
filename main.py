import discord
import asyncio
import os
import time
import math
from discord.ext import commands
from GameHandler import GameHandler
from InterfaceHandler import InterfaceHandler

exec(open("env.py").read())

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

GH = GameHandler()
IH = InterfaceHandler(bot)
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

@bot.event
async def on_ready():
  print("Bot is online")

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

# @bot.command(help="It's a secret ;) Try it and see what happens")
# async def secret(ctx):
#   try:
#     user = ctx.author
#     timeout = time.time() + 60*1
#     await user.send(f"Hello {user.name} ! In order to prepare some super secret badge giveaway, we need your help. I'll just need you to give me a secret word (don't tell it to anyone else !). For this to work best, it needs to be a somewhat common word, but not so common that someone else might pick it. You can change your secret word whenever you want by using the command again. Okay, now you can tell me by responding to this message in the next minute !")
#     def check(msg):
#       return msg.author == ctx.author and ("Direct Message" in str(msg.channel))
#     msg = await bot.wait_for("message", check=check, timeout=timeout)
    
#     GH.save_secret_word(ctx.author.name, msg.content)
    
#     await user.send(f"Thank you for participating ! I noted the word **{msg.content}** for you ! You can change it anytime by reusing the *!secret* command ^^")
#   except Exception as e:
#     print(e)
#     await ctx.send(f"Sorry {ctx.author.name}, something went wrong with your bingo command, please try again. If the issue persists, contact Valouz.")


## infos
@bot.command(help="Get explanation on what badge is what", aliases=["ba"])
async def badges(ctx):
  badges = GH.get_all_active_badges()
  await IH.print_item_list(ctx, badges, "badge")

@bot.command(help="Get bingo infos on a user", aliases=["i"])
async def info(ctx, user: discord.Member=commands.parameter(default=None, description="You can tag the user you want infos on. Default is you")):
  if IH.channel_is_not_okay(ctx):
    return
  if user == None:
    user = ctx.author.name
  await IH.show_user_badges(ctx, str(user))

@bot.command(help="Get bingo card infos of a user", aliases=["ci"])
async def cardinfo(ctx, user: discord.Member=commands.parameter(default=None, description="You can tag the user you want infos on. Default is you")):
  if IH.channel_is_not_okay(ctx):
    return
  if user == None:
    user = ctx.author.name
  genre = IH.get_genre_from_channel(ctx)
  if genre != "":
    await IH.show_user_board_info(ctx, str(user), genre)
  else:
    message = await IH.ask_genre(ctx)
    timeout = time.time() + 60*2
    while time.time() < timeout:
      reaction = await IH.check_reaction_to_genre(ctx, message.id)
      if reaction["valid"]:
        await IH.show_user_board_info(ctx, str(user), reaction['genre'])


@bot.command(help="Get books a user has read", aliases=["bo"])
async def books(ctx, user: discord.Member=commands.parameter(default=None, description="You can tag the user you want books of. Default is you")):
  if IH.channel_is_not_okay(ctx):
    return
  if user == None:
    user = ctx.author.name
  user_name = str(user)
  books = GH.get_user_books(user_name)
  await IH.print_item_list(ctx, books, "book", user_name)


## Board actions
@bot.command(help="Declare you've made a bingo", aliases=["bi"])
async def bingo(ctx, genre=commands.parameter(default="", description="You can specify the genre in which you got bingo")):
  if IH.channel_is_not_okay(ctx):
    return
  try:
    if genre not in genre_names or genre == "":
      genre = await IH.determine_genre(ctx)
    if genre != "":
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
  if IH.channel_is_not_okay(ctx):
    return
  try:
    if genre not in genre_names or genre == "":
      genre = await IH.determine_genre(ctx)
    if genre != "":
      message = GH.cancel_bingo(ctx.author.name, genre)
      await ctx.send(message)
      new_badge = GH.give_participation_badge(ctx.author.name)
      if new_badge:
        ctx.send(f"Congratulations **{ctx.author.name}**! You've won the participation badge for this quarter !")
  except Exception as e:
    print(e)
    await ctx.send(f"Sorry {ctx.author.name}, something went wrong with your bingo command, please try again. If the issue persists, contact Valouz.")

# @bot.command(help="Tick a bingo box", aliases=["t"])
# async def tick(ctx, genre=commands.parameter(default="", description="You can specify the genre in which you want to tick a box")):
#   if IH.channel_is_not_okay(ctx):
#     return
#   try:
#     if genre not in genre_names or genre == "":
#       genre = await IH.determine_genre(ctx)
#     if genre != "":
#       nb_total_prompts = await IH.ask_which_prompt(ctx, genre)
#       timeout = time.time() + 60*1
#       stay = True
#       while time.time() < timeout and stay:
#         response_msg = await IH.wait_for_message(ctx)
#         prompt_nb = int(response_msg)
#         if prompt_nb < 0 or prompt_nb > nb_total_prompts:
#           await ctx.send("I'm sorry boo, I didn't get that. Please try again.")
#         else:
#           message = GH.validate_prompt(ctx.author.name, genre, prompt_nb)
#           await ctx.send(message)
#           await GH.check_every_genre_badge(ctx, ctx.author.name)
#           await GH.check_card_full(ctx, ctx.author.name, genre)
#           GH.give_participation_badge(ctx.author.name)
#   except ValueError as v:
#     print(v)
#   except Exception as e:
#     print(e)
#     await ctx.send(f"Sorry {ctx.author.name}, something went wrong with your tickbox command, please try again. If the issue persists, contact Valouz.")

# @bot.command(help="Untick bingo box", aliases=["u"])
# async def untick(ctx, genre=commands.parameter(default="", description="You can specify the genre in which you want to untick a box")):
#   try:
#     if channel_is_not_okay(ctx):
#       return
#     stay = False
#     if genre not in genre_names or genre == "":
#       genre = get_genre_from_channel(ctx)
#       if genre == "":
#         timeout = time.time() + 60*1
#         stay = True
#         await ask_genre(ctx)
#         while time.time() < timeout and stay:
#           genre_emoji = await wait_for_reaction(ctx)
#           for key in GH.genre_react_emojis:
#             if GH.genre_react_emojis[key] == str(genre_emoji):
#               genre = key
#               stay = False
#     if not stay:
#       nb_total_prompts = await ask_which_prompt(ctx, genre)
#       timeout = time.time() + 60*1
#       stay = True
#       while time.time() < timeout and stay:
#         response_msg = await wait_for_message(ctx)
#         prompt_nb = int(response_msg)
#         if prompt_nb < 0 or prompt_nb > nb_total_prompts:
#           await ctx.send("I'm sorry boo, I didn't get that. Please try again.")
#         else:
#           message = GH.cancel_prompt(ctx.author.name, genre, prompt_nb)
#           await ctx.send(message)
#           await GH.check_card_full(ctx, ctx.author.name, genre)
#           await GH.check_every_genre_badge(ctx, ctx.author.name)
#       GH.give_participation_badge(ctx.author.name)
#   except ValueError as v:
#     print(v)
#   except Exception as e:
#     print(e)
#     await ctx.send(f"Sorry {ctx.author.name}, something went wrong with your untick command, please try again. If the issue persists, contact Valouz.")


# ##Scraping
# @bot.command(help="Import your reading progress from PB", aliases=["p"])
# async def pbimport(ctx, username=commands.parameter(default="", description="If you're using it for the first time, you need to give your PB username after the command name. Make sure to include Caps and everything")): 
#   try:
#     if channel_is_not_okay(ctx):
#       return
#     user_name = ctx.author.name
#     await ctx.send(f"No problem **{user_name}** ! Don't fret, but this might take a few minutes. Especially if you've read a lot this year :smirk: ")
#     res = await GH.import_books(user_name, username)
#     await ctx.send(res[0])
#     await GH.check_books_read_badge(ctx, user_name, len(res[1]))
#     GH.give_participation_badge(user_name)
#     await print_book_list(ctx, res[1], user_name)
#   except Exception as e:
#     print(e)
#     await ctx.send(f"Sorry {ctx.author.name}, something went wrong with your pbimport command, please try again. If the issue persists, contact Valouz.")

# @bot.command(help="Get a pdf with my pb library", aliases=["l"])
# async def library(ctx, username=commands.parameter(default="", description="If you're using it for the first time, you need to give your PB username after the command name. Make sure to include Caps and everything")):
#   try:
#     await ctx.send(f"Okay **{ctx.author.name}**, hold on, this will take some time.")
#     filename = await GH.get_library(ctx.author.name, username)
#     if filename == "":
#       await ctx.send(f"Sorry **{username}**, I need a valid pb username. Make sure you took cap letters into account.")
#     else:
#       await ctx.send("Here is your pdf with the current state of your pb library !!")
#       await ctx.send(file=discord.File(filename))
#   except Exception as e:
#     print(e)
#     await ctx.send(f"Sorry **{ctx.author.name}**, something went wrong with your pbimport command, please try again. If the issue persists, contact Valouz.")

# @bot.command(help="admin stuff, don't mind it", aliases=["z"])
# async def zadmin(ctx):
#   try:
#     if ctx.author.name != "valouzpepouze":
#       await ctx.send("You're not an admin")
#       return
#     await GH.check_green_cover_badge()
#     await ctx.send("Done")
#   except Exception as e:
#     print(e)
#     await ctx.send(f"Something went wronf admin")

token = os.environ['TOKEN']
bot.run(token)