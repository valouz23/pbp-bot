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

@bot.command(help="It's a secret ;) Try it and see what happens")
async def secret(ctx):
  try:
    user = ctx.author
    if not GH.user_consented(user.name):
      ask_consent = await ctx.send(f"Okay, **{user.name}**, i need to DM you to send you the super secret instructions (it's not much, but it's secret). Are you comfortable with me DMing you ?\nReact with {IH.prev_emoji} for **no** and {IH.next_emoji} for **yes**.\n(Note that if you say yes, i'll remember and won't ask you again so you don't have to respond every time there is a command that needs DMing. But if you want to unconsent, just ask Valouz and she'll take care of it)")
      await ask_consent.add_reaction(IH.prev_emoji)
      await ask_consent.add_reaction(IH.next_emoji)
      reaction = await IH.wait_for_reaction(ctx, ask_consent.id)
      emoji_reaction = str(reaction)
      if emoji_reaction == IH.prev_emoji:
        await ctx.send(f"Okay **{user.name}** no problem. If you still want to participate in this and just don't want my dm (🥲), you can DM Valouz about it.")
      if emoji_reaction == IH.next_emoji:
        GH.user_gives_consent(user.name)
    if GH.user_consented(user.name):
      await user.send(f"Hello ! In order to prepare some super secret badge giveaway, we need your help. I'll just need you to give me a secret word (don't tell it to anyone else !).\nFor this to work best, it needs to be a somewhat common word, but not so common that someone else might pick it. You can change your secret word whenever you want by using the command again.\nOkay, now you can tell me by responding to this message in the next minute ! If you need more time to think, take it, and then just reuse the command ^^")
      timeout = time.time() + 60*1
      def check(msg):
        return msg.author == ctx.author and ("Direct Message" in str(msg.channel))
      msg = await bot.wait_for("message", check=check, timeout=timeout)
      
      GH.save_secret_word(ctx.author.name, msg.content)
      
      await user.send(f"Thank you for participating ! I noted the word **{msg.content}** for you ! You can change it anytime by reusing the *!secret* command ^^")
  except Exception as e:
    print(e)
    # await user.send(f"Sorry {ctx.author.name}, something went wrong with your bingo command, please try again. If the issue persists, contact Valouz.")


## infos
@bot.command(help="Get explanation on what badge is what", aliases=["ba"])
async def badges(ctx):
  badges = GH.get_all_active_badges()
  await IH.print_item_list(ctx, IH.remake_badge_list(badges), "badge")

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

@bot.command(help="Tick a bingo box", aliases=["t"])
async def tick(ctx, genre=commands.parameter(default="", description="You can specify the genre in which you want to tick a box")):
  if IH.channel_is_not_okay(ctx):
    return
  try:
    if genre not in genre_names or genre == "":
      genre = await IH.determine_genre(ctx)
    if genre != "":
      nb_total_prompts = await IH.ask_which_prompt(ctx, genre)
      timeout = time.time() + 60*1
      while time.time() < timeout:
        response_msg = await IH.wait_for_message(ctx)
        response_msg_split = response_msg.split(",")
        for res in response_msg_split:
          try:
            prompt_nb = int(res)
            if prompt_nb > 0 and prompt_nb <= nb_total_prompts:
              message = GH.validate_prompt(ctx.author.name, genre, prompt_nb)
              await ctx.send(message)
              await GH.check_every_genre_badge(ctx, ctx.author.name)
              await GH.check_card_full(ctx, ctx.author.name, genre)
              GH.give_participation_badge(ctx.author.name)
          except ValueError as v:
            if '!' in response_msg:
              return
  except Exception as e:
    print(e)
    await ctx.send(f"Sorry {ctx.author.name}, something went wrong with your tickbox command, please try again. If the issue persists, contact Valouz.")

@bot.command(help="Untick bingo box", aliases=["u"])
async def untick(ctx, genre=commands.parameter(default="", description="You can specify the genre in which you want to untick a box")):
  if IH.channel_is_not_okay(ctx):
    return
  try:
    if genre not in genre_names or genre == "":
      genre = await IH.determine_genre(ctx)
    if genre != "":
      nb_total_prompts = await IH.ask_which_prompt(ctx, genre)
      timeout = time.time() + 60*1
      while time.time() < timeout:
        response_msg = await IH.wait_for_message(ctx)
        response_msg_split = response_msg.split(",")
        for res in response_msg_split:
          try:
            prompt_nb = int(res)
            if prompt_nb > 0 and prompt_nb <= nb_total_prompts:
              message = GH.cancel_prompt(ctx.author.name, genre, prompt_nb)
              await ctx.send(message)
              await GH.check_every_genre_badge(ctx, ctx.author.name)
              await GH.check_card_full(ctx, ctx.author.name, genre)
              GH.give_participation_badge(ctx.author.name)
          except ValueError as v:
            if '!' in response_msg:
              return
  except Exception as e:
    print(e)
    await ctx.send(f"Sorry {ctx.author.name}, something went wrong with your untick command, please try again. If the issue persists, contact Valouz.")


##Scraping
@bot.command(help="Import your reading progress from PB.", aliases=["p"])
async def pbimport(ctx, username=commands.parameter(default="", description="If you're using it for the first time, you need to give your PB username after the command name. Make sure to include Caps and everything")): 
  try:
    if IH.channel_is_not_okay(ctx):
      return
    user_name = ctx.author.name
    await ctx.send(f"No problem **{user_name}** ! Don't fret, but this might take a few minutes. Especially if you've read a lot this year :smirk: ")
    import_res = await GH.import_books(user_name, username)
    if len(import_res[1]) != 0:
      list_res = await GH.check_list_badges(user_name)
      await GH.check_books_read_badge(ctx, user_name, len(import_res[1]))
      GH.give_participation_badge(user_name)
      await ctx.send(import_res[0])
      if len(list_res) != 0:
        for badge in list_res:
          await ctx.send(f"Congrats {user_name} ! You've won the {badge.discord_name} badge !")
      await IH.print_item_list(ctx, import_res[1], "book", user_name)
    else:
      await ctx.send(import_res[0])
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
    await ctx.send('okay hold on')
    await GH.update_pb_lists_content()
    users = DH.basic_select("*", "user")
    for user in users:
      if user['pb_name'] != "":
        books = await Scraper.get_books_of_user_and_save_them(user['pb_name'])
        for book in books:
          DH.user_read_book(user['id'], book.id)
      await ctx.send(f"done with {user['pb_name']}")
    await ctx.send("Done")
  except Exception as e:
    print(e)
    await ctx.send(f"Something went wronf admin")

# @bot.command(help="for testing purposes, don't mind me")
# async def test(ctx):
#   await Scraper.add_read_date_and_uuid()

token = os.environ['TOKEN']
bot.run(token)