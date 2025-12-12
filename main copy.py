import discord
import asyncio
import datetime
import json
import os
import emoji
import time
import math
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

basic_user_data = {
  "main_card": [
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
  "book_list": [],
  "achievements": {
    "bingo": {
      "main": ""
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
    },
    "fullcard": {
      "main": ""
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
    },
    "2026" : [],
    "naughty" : [],
    "most_checks": 0,
    "every_genre": False,
  }
}

genre_list = ["classics", "fantasy", "horror", "litfic", "mystery", "non-fic", "retelling", "romance", "sci-fi", "smut"]
list_card_prompts = {
  "main": [
    "Rate a book 5 stars",
    "From J&Ls favourites shelves",
    "Special event badge",
    "From a list someone else made",
    "read in the place it was inspired by",
    "Be the first to post in a forum",
    "Champion in Side Quest",
    "Read in a cool location",
    "New Main Quest Badge",
    "Published before 2000",
    "Someone else's 'My Taste'",
    "PB Readalong book",
    "Complete your reading goal",
    "Level up",
    "Buddy read",
    "Completionist in Side Quest",
    "Bingo in a Mini Board",
    "Long-term TBR book",
    "Complete a Mini Board",
    "Gold in Main Quest",
    "Based on a 1 star review",
    "All Special Event badges",
    "Released in 2026",
    "With food, then make that food",
    "From a Quest you're not in"
  ],
  "classics": [
    "More than 400 pages",
    "Mythological",
    "Latin American Author",
    "One you had to read in school",
    "Gothic",
    "Less than 200 pages",
    "Debated Author",
    "British Author",
    "Russian"
  ],
  "fantasy": [
    "Extreme Weather",
    "Found Family",
    "Death Personified",
    "Immortality as a theme",
    "The one you're scared of!",
    "Magical Books",
    "Magic with Colour",
    "A different world",
    "Animal Companion"
  ],
  "horror": [
    "Cosmic",
    "Mermaids After Dark",
    "Cannibalism",
    "Queer",
    "Haunted House",
    "Botanical",
    "Horrors From Beyond",
    "Witches",
    "Folk"
  ],
  "litfic": [
    "Dysfunctional Family",
    "Prominently Featured City",
    "Motherhood",
    "Japanes Fiction",
    "Pretty Cover",
    "Romance Subplot",
    "Power of Friendship",
    "Coming of Age",
    "Unlikeable MC"
  ],
  "mystery": [
    "Arsehole Victim",
    "You solved the mystery before the end",
    "Forest Setting",
    "Paranormal",
    "Incompetent Police",
    "Red Herring",
    "Know the killer from the start",
    "Famous Detective",
    "Nordic Countries"
  ],
  "non-fic": [
    "Animals",
    "The story of [niche object]",
    "Nature",
    "Self-Development",
    "Memoir",
    "History",
    "Social Movement",
    "Science",
    "True Crime"
  ],
  "retellings": [
    "Frankenstein",
    "Greek Myth",
    "Snow White",
    "Shakespeare",
    "Favourite Childhood Fairytale",
    "Beauty and the Beast",
    "Little Mermaid",
    "Cinderella",
    "Grimm Brothers"
  ],
  "romance": [
    "Forbidden Love",
    "Billionaire",
    "Plus-sized MC",
    "Ennemise to Lovers",
    "Fake Dating",
    "Small Town",
    "Poly/Why Choose",
    "Queer Leads",
    "Age Gap"
  ],
  "sci-fi": [
    "Clones",
    "Mega structures",
    "Video Games",
    "Robot Character",
    "Aliens",
    "Time Travel",
    "Alternate History",
    "Dystopian",
    "Simulation"
  ],
  "smut": [
    "Omegaverse",
    "Creature",
    "Shifter x Human",
    "BDSM",
    "Humanoid Monster",
    "Inanimate Objects",
    "Fictional Adult-Content Stars",
    "Threesome",
    "Taboo Topic"
  ]
}

achievement_badges = {
  "bingo_main": "-",
  "bingo_classics": "-",
  "bingo_fantasy": "-",
  "bingo_horror": "-",
  "bingo_litfic": "-",
  "bingo_mystery": "-",
  "bingo_non-fic": "-",
  "bingo_retelling": "-",
  "bingo_romance": "-",
  "bingo_sci-fi": "-",
  "bingo_smut": "-",
  "fullcard_main": "-",
  "fullcard_classics": "-",
  "fullcard_fantasy": "-",
  "fullcard_horror": "-",
  "fullcard_litfic": "-",
  "fullcard_mystery": "-",
  "fullcard_non-fic": "-",
  "fullcard_retelling": "-",
  "fullcard_romance": "-",
  "fullcard_sci-fi": "-",
  "fullcard_smut": "-",
  "most_uniques": "-",
  "2026": "-",
  "naughty": "-",
  "most_checks": "-",
  "every_genre": "-"
}
genre_emojis = {
  "classics": "\N{Classical Building}",
  "fantasy": "\N{Crystal Ball}",
  "horror": "\N{Ghost}",
  "litfic": "\N{Fire}",
  "mystery": "\N{Bust in Silhouette}",
  "non-fic": "\N{Rocket}",
  "retelling": "\N{Fairy}",
  "romance": "\N{Anatomical Heart}",
  "sci-fi": "\N{Alien Monster}",
  "smut": "\N{Peach}"
}
next_emoji = "▶️"
prev_emoji = "◀️"
check_emoji = "✅"
thumbs_up_emoji = "👍"
thumbs_down_emoji = "👎"
datetime_format = "%m/%d/%Y, %H:%M:%S"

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

def save_bingo(ctx, data, bingo_type, file_name):
  now = datetime.datetime.now().strftime(datetime_format)
  if bingo_type == "main":
    name = "bingo"
  else:
    name = bingo_type + " bingo"
  if data == {}:
    data = basic_user_data
  data["achievements"]["bingo"][bingo_type] = now
  save_data(file_name, data)
  return(f"Congrats on your {name} !")

def cancel_bingo(ctx, data, bingo_type, file_name):
  if bingo_type == "main":
    name = "bingo"
  else:
    name = bingo_type + " bingo"
  if data == {}:
    data = basic_user_data
  data["achievements"]["bingo"][bingo_type] = ""
  save_data(file_name, data)
  return(f"Your {name} has been successfully canceled")

def save_book(ctx, data, title, file_name):
  data["book_list"].append(title)
  save_data(file_name, data)
  return(f"Congrats on finishing {title} !")

def check_has_bingo(ctx, data, genre):
  card = data[genre + "_card"]
  size = len(card)
  ## columns
  if card[0][0] and card[1][0] and card[2][0] and card[3][0] and card[4][0]:
    return True
  if card[0][1] and card[1][1] and card[2][1] and card[3][1] and card[4][1]:
    return True
  if card[0][2] and card[1][2] and card[2][2] and card[3][2] and card[4][2]:
    return True
  if card[0][3] and card[1][3] and card[2][3] and card[3][3] and card[4][3]:
    return True
  if card[0][4] and card[1][4] and card[2][4] and card[3][4] and card[4][4]:
    return True
  ## lines
  if card[0][0] and card[0][1] and card[0][2] and card[0][3] and card[0][4]:
    return True
  if card[1][0] and card[1][1] and card[1][2] and card[1][3] and card[1][4]:
    return True  
  if card[2][0] and card[2][1] and card[2][2] and card[2][3] and card[2][4]:
    return True  
  if card[3][0] and card[3][1] and card[3][2] and card[3][3] and card[3][4]:
    return True  
  if card[4][0] and card[4][1] and card[4][2] and card[4][3] and card[4][4]:
    return True
  ## diagonals
  if card[0][0] and card[1][1] and card[2][2] and card[3][3] and card[4][4]:
    return True
  if card[0][4] and card[1][3] and card[2][2] and card[3][1] and card[4][0]:
    return True
  return False

async def ask_bingo_prompt(ctx, user_data, genre, message_content_base):
  prompt_list = list_card_prompts[genre]
  nb_total_prompts = len(prompt_list)
  modulo = int(math.sqrt(nb_total_prompts))

  message_content = message_content_base
  for i in range(nb_total_prompts):
    message_content += "\n" + str(i) + " - " + prompt_list[i]
    if user_data[genre + "_card"][i//modulo][i%modulo]:
      message_content += " " + check_emoji
  await ctx.send(message_content)
  def check(msg):
    return msg.author == ctx.author
  msg = await bot.wait_for("message", check=check)
  return int(msg.content)

async def ask_genre(ctx, message):
  genre = ""
  pick_genre_message_content = message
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
  
  return genre

async def ask_main_or_genre(ctx, message_content):
  message = await ctx.send(message_content)
  await message.add_reaction(thumbs_up_emoji)
  await message.add_reaction(thumbs_down_emoji)

  def check(reaction, user):
    return user == ctx.author
  reaction = await bot.wait_for("reaction_add", check=check)
  emoji_reaction = reaction[0]
  return (str(emoji_reaction) == thumbs_up_emoji)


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
  file_name = ctx.author.name + ".json"
  author_data = load_data(file_name)
  bot_message = save_bingo(ctx, author_data, "main", file_name)
  await ctx.send(bot_message)

@bot.command(help="Cancel the bingo you've declared, shortcut $cb", aliases=["cb"])
async def cancelbingo(ctx):
  file_name = ctx.author.name + ".json"
  author_data = load_data(file_name)
  bot_message = cancel_bingo(ctx, author_data, "main", file_name)
  await ctx.send(bot_message)

@bot.command(help="Declare you've made a bingo in a genre bingo card, shortcut $gb", aliases=["gb"])
async def genrebingo(ctx, genre=""):
  author = ctx.author.name
  file_name = author + ".json"
  author_data = load_data(file_name)
  if genre not in genre_list:
    genre = await ask_genre(ctx, "What genre did you get bingo on ? React to this message to tell me :\n")
  if genre == "":
      await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")
  else:
    bot_message = save_bingo(ctx, author_data, genre, file_name)
    await ctx.send(bot_message)

@bot.command(help="Cancel the genre bingo you've declared, shortcut $cgb", aliases=["cgb"])
async def cancelgenrebingo(ctx, genre=""):
  author = ctx.author.name
  file_name = author + ".json"
  author_data = load_data(file_name)
  if genre not in genre_list:
    genre = await ask_genre(ctx, "What genre did you want to cancel your bingo on ? React to this message to tell me :\n")
  if genre == "":
      await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")
  else:
    bot_message = cancel_bingo(ctx, author_data, genre, file_name)
    ctx.send(bot_message)


@bot.command(help="Check a bingo box, shortcut $c", aliases=["c"])
async def checkbox(ctx, bingo_type=""):
  file_name = ctx.author.name + ".json"
  author_data = load_data(file_name)
  if (bingo_type != "main") and (bingo_type not in genre_list):
    is_main = await ask_main_or_genre(ctx, "Do you want to check a box on the main card ? Thumbs up for yes, thumbs down for no (meaning you want to check on a genre card)")
    if is_main:
      bingo_type = "main"
    else:
      bingo_type = await ask_genre(ctx, "What genre did you want to check a box on ? React to this message to tell me :\n")
  if (bingo_type == "main") or (bingo_type in genre_list):
    if bingo_type == "main":
      nb_total_prompts = 25
    else:
      nb_total_prompts = 9
    modulo = int(math.sqrt(nb_total_prompts))

    pick_prompt_message_content = "Yay ! Which prompt did you complete ? Respond with the number corresponding to the prompt :\n"
    response_nb = await ask_bingo_prompt(ctx, author_data, bingo_type, pick_prompt_message_content)

    if response_nb < 0 or response_nb >= nb_total_prompts:
      await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")
    else:
      author_data[bingo_type + "_card"][response_nb//modulo][response_nb%modulo] = True
      save_data(file_name, author_data)
      await ctx.send(f"Congrats on validating *{list_card_prompts[bingo_type][response_nb]}* prompt ! And don't forget to check if you have bingo ;)")
  else:
    await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")

@bot.command(help="Uncheck a bingo box, shortcut $u", aliases=["u"])
async def uncheckbox(ctx, bingo_type=""):
  file_name = ctx.author.name + ".json"
  author_data = load_data(file_name)
  if (bingo_type != "main") and (bingo_type not in genre_list):
    is_main = await ask_main_or_genre(ctx, "Do you want to uncheck a box on the main card ? Thumbs up for yes, thumbs down for no (meaning you want to uncheck on a genre card)")
    if is_main:
      bingo_type = "main"
    else:
      bingo_type = await ask_genre(ctx, "What genre did you want to uncheck a box on ? React to this message to tell me :\n")
  if (bingo_type == "main") or (bingo_type in genre_list):
    if bingo_type == "main":
      nb_total_prompts = 25
    else:
      nb_total_prompts = 9
    modulo = int(math.sqrt(nb_total_prompts))

    pick_prompt_message_content = "Which prompt did you want to uncheck ? React to the displayed prompt to validate it :\n"
    response_nb = await ask_bingo_prompt(ctx, author_data, bingo_type, pick_prompt_message_content)

    if response_nb < 0 or response_nb >= nb_total_prompts:
      await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")
    else:
      author_data[bingo_type + "_card"][response_nb//modulo][response_nb%modulo] = False
      save_data(file_name, author_data)
      await ctx.send(f"I did remove the *{list_card_prompts[bingo_type][response_nb]}* prompt. Be sure to cancel your bingo if you have to ;)")
  else:
    await ctx.send("I'm sorry I didn't get that. Please try again from the beginning. If the issue persists, contact Valouz.")


@bot.command(help="Get infos (related to bingo only) on a user, shortcut $i", aliases=["i"])
async def info(ctx, user: discord.Member=None):
  if user == None:
    user = ctx.author.name
  user_name = str(user)
  file_name = user_name + ".json"
  user_data = load_data(file_name)
  if user_data == {}:
    await ctx.send(f"It seems this person either isn't on the server, or have not participated in the bingo yet.")
  else:
    message_content = f"Here is the bingo related info for the user {user_name} :\n"
    message_content += f"Bingo"
    if user_data["achievements"]["bingo"]["main"] != "":
      message_content += f" {check_emoji}"
    for genre in genre_list:
      message_content += f"\nBingo in {genre}"
      if user_data["achievements"]["bingo"][genre] != "":
        message_content += f" {check_emoji}"
    message_content += f"\n\n If you want more infos specific to bingo cards use $cardinfos. If you want infos on books read, use $books"
    await ctx.send(message_content)

@bot.command(help="Get infos (related to bingo only) on a user, shortcut $i", aliases=["ci"])
async def cardinfo(ctx, user: discord.Member=None):
  if user == None:
    user = ctx.author.name
  user_name = str(user)
  file_name = user_name + ".json"
  user_data = load_data(file_name)
  if user_data == {}:
    await ctx.send(f"It seems this person either isn't on the server, or have not participated in the bingo yet.")
  else:
    is_main = await ask_main_or_genre(ctx, "Do you want to get info on the main card ? Thumbs up for yes, thumbs down for no (meaning you want to get info on a genre card)")
    if is_main:
      bingo_type = "main"
    else:
      bingo_type = await ask_genre(ctx, "What genre did you want to check a box on ? React to this message to tell me :\n")
    prompt_list = list_card_prompts[bingo_type]
    nb_total_prompts = len(prompt_list)
    modulo = int(math.sqrt(nb_total_prompts))
    message_content = f"Here is the state of {user}'s {bingo_type} bingo card :\n"
    for i in range(nb_total_prompts):
      message_content += "\n- " + prompt_list[i]
      if user_data[bingo_type + "_card"][i//modulo][i%modulo]:
        message_content += " " + check_emoji
    await ctx.send(message_content)


@bot.command(help="Say you've finished a book")
async def read(ctx, *args):
  title = ' '.join(args)
  author = ctx.author.name
  file_name = author + ".json"
  author_data = load_data(file_name)
  if author_data == {}:
    author_data = basic_user_data
  bot_message = save_book(ctx, author_data, title, file_name)
  await ctx.send(bot_message)

@bot.command(help="Get books you have read")
async def books(ctx, user: discord.Member=None):
  if user == None:
    user = ctx.author.name
  user_name = str(user)
  file_name = user_name + ".json"
  author_data = load_data(file_name)
  if author_data == {}:
    await ctx.send(f"It seems this person either isn't on the server, or have not participated in the bingo yet.")
  else:
    response_message = f"\nHere is the list of books {user} has read this year :\n"
    for book in author_data["book_list"]:
      response_message += f"- {book}\n"
    
    await ctx.send(response_message)


@bot.command(help="Get the rules of the 2026 bingo, shortcut $r", aliases=["r"])
async def rules(ctx):
  message = "This bingo challenge is meant to be played all through 2026.\n"
  message += "- There are multiple bingo cards that you can complete, available in the 'bingo-2026' channel, and there is a thread for each card. There is a main bingo card with 25 prompts that are general goals for the year, and 10 mini bingo cards that are genre specific.\n"
  message += "- You can choose to do any of the cards, or not do any of course, you do you. Some of the prompts from the main card are related to the mini bingo cards though, so keep that in mind.\n"
  message += "- You can use a book to check multiple boxes of course, and there is even a special prize for the user(s) who checks the most boxes (all cards mixed) with only one book.\n"
  message += "- Speaking of special prizes, we have prepared a mini list of achievements you can try to get all through this bingo, the most obvious ones being, be the first to get a bingo, and be the first to complete a card fully.\n"
  message += "- Finally, there is this bot that has been created, to help you keep track of chere you're at in the bingo. It does not know much, but you can tell it about the boxes you've checked, and ask it about chere you're at on your bingo, and where other people are at too. If you don't know how to use it, just type '!help' in the channel, and it will tell you what it can do. If it's still unclear, or if it does not work correctly, you can always ask valouz, she's responsible for it.\n"
  message += "Hope this helped. Have a nice bingo !"
  await ctx.send(message)

@bot.command(help="Get the list of achievements, shortcut $a", aliases=["a"])
async def achievements(ctx):
  message = "We've also created some badges you can get if you complete some special achievements. Here is the list :\n\n"
  message += f"{achievement_badges["first_bingo_main"]} First person to get bingo on the main card\n"
  message += f"{achievement_badges["first_fullcard_main"]} First person to fully complete the main card\n"
  message += f"{achievement_badges["first_bingo_classics"]} First person to get bingo on a genre card (example is from classics genre)\n"
  message += f"{achievement_badges["first_fullcard_classics"]} First person to fully complete a genre card (example is from classics genre)\n"
  message += f"{achievement_badges["most_uniques"]} Read the largest amount of unique (no one else participating read them this year) books\n"
  message += f"{achievement_badges["2026"]} Read the most 2026 releases (largest percentage)\n"
  message += f"{achievement_badges["naughty"]} Naughtiest reader (largest percentage of smutty books)\n"
  message += f"{achievement_badges["most_checks"]} Check the most boxes (over the main and genre cards) with only one book"

  message += f"\nParticipative achievements :\n"
  message += f"{achievement_badges["every_genre"]} Read from every genre bingo card\n"
  message += f"{achievement_badges["bingo_main"]} Got a bingo on the main card\n"
  message += f"{achievement_badges["bingo_classics"]} Got a bingo on specific genre card (example is from classics genre)\n"
  message += f"{achievement_badges["fullcard_main"]} Complete the main bingo card fully\n"
  message += f"{achievement_badges["fullcard_classics"]} Complete a genre bingo card fully (example is from classics genre)\n"

  message += "\n To see someone's badges, use $badges"
  await ctx.send(message)

@bot.commmand(help="Get badges of user, shortcut $b", aliases['b'])
async def badges(ctx, user: discord.Member=None):
  if user == None:
    user = ctx.author.name


bot.run("MTQ0NTkxMjIxMTQ4OTk0Nzc4Mw.GchrPr.3XR_gFHDXN62pVk6uD7U7WopSAilIUneQPT0YY")