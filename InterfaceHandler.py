import discord
import time
import math
from discord.ext import commands
from GameHandler import GameHandler
from data.models.badge import Badge

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

next_emoji = "▶️"
prev_emoji = "◀️"
action_timeout = 60*2
reaction_timeout = 60*1

GH = GameHandler()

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

def remake_badge_list(list_items):
  grouped_list_items = []
  list_indexes = list(range(len(list_items)))
  while len(list_indexes) != 0:
    i = list_indexes[0];
    if "bingo" in list_items[i].name:
      type_bingo = list_items[i].name[5:]
      every_type_item = [x for x in list_items if type_bingo in x.name]
      new_discord_name = ''
      for item in every_type_item:
        new_discord_name += item.discord_name
        item_index = list_items.index(item)
        list_indexes.remove(item_index)
      new_badge = Badge(0, type_bingo, new_discord_name, 1, "bingo/fullcard in " + list_items[i].description)
      grouped_list_items.append(new_badge)
    elif "testing" in list_items[i].name:
      type_bingo = list_items[i].name[0:-5]
      every_type_item = [x for x in list_items if "testing" in x.name]
      new_discord_name = ''
      for item in every_type_item:
        new_discord_name += item.discord_name
        item_index = list_items.index(item)
        list_indexes.remove(item_index)
      new_badge = Badge(0, "testing", new_discord_name, 1, "Helped test/design the bot");
      grouped_list_items.append(new_badge)
    elif "_read" in list_items[i].name:
      every_type_item = [x for x in list_items if "_read" in x.name]
      new_discord_name = ''
      for item in every_type_item:
        new_discord_name += item.discord_name
        item_index = list_items.index(item)
        list_indexes.remove(item_index)
      new_badge = Badge(0, "number_read", new_discord_name, 1, "Read over 100/50/25/10/5 books");
      grouped_list_items.append(new_badge)
    elif "planktonn_" in list_items[i].name:
      type_badge = list_items[i].name[9:-6]
      every_type_item = [x for x in list_items if type_badge in x.name]
      new_discord_name = ''
      if "bronze" not in list_items[i].name:
        bronze = every_type_item[2]
        gold = every_type_item[0]
        every_type_item[0] = bronze
        every_type_item[2] = gold
      for item in every_type_item:
        new_discord_name += item.discord_name
        item_index = list_items.index(item)
        list_indexes.remove(item_index)
      new_badge = Badge(0, type_badge, new_discord_name, 1, "Read over 5/10/15 " + list_items[i].description)
      grouped_list_items.append(new_badge)
    else:
      grouped_list_items.append(list_items[i])
      list_indexes.remove(i)
  return grouped_list_items

async def print_item_page(ctx, items, page_nb, nb_total_pages, old_message, print_type):
  message_content = ""
  if print_type == "badge":
    for item in items:
      if item.name != "goosie_coffee":
        message_content += f"{item.discord_name} {item.description}\n"
  if print_type == "book":
    for item in items:
      message_content += f"**{item.title}** by *{item.author}*\n"
  message_content += f"page {page_nb}/{nb_total_pages}"
  if old_message == "":
    message = await ctx.send(message_content)
  else:
    message = await old_message.edit(content=message_content)
  await message.add_reaction(prev_emoji)
  await message.add_reaction(next_emoji)
  
  return message

async def get_display_name(ctx, user):
  member = await ctx.guild.fetch_member(user.id)
  if member.nick != None:
    return member.nick
  else:
    return user.display_name

async def ask_genre(ctx):
  member = ctx.author
  member_name = await get_display_name(ctx, member)
  message_content = f"Okay **{member_name}** sooooo... What type are we talking about ? React with the corresponding emoji please :\n"
  for key in GH.genre_react_emojis:
    message_content += GH.genre_react_emojis[key] + " : " + key + "\n"
  pick_genre_message = await ctx.send(message_content)
  for key in GH.genre_react_emojis:
    await pick_genre_message.add_reaction(GH.genre_react_emojis[key])
  return pick_genre_message

class InterfaceHandler:
  def __init__(self, bot):
    self.next_emoji = "▶️"
    self.prev_emoji = "◀️"
    self.bot = bot

  #use bot
  async def wait_for_message(self, ctx):
    def check(msg):
      return msg.author == ctx.author
    msg = await self.bot.wait_for("message", check=check)
    return msg.content

  async def wait_for_reaction(self, ctx, message_id):
    def check(reaction, user):
      return user == ctx.author and reaction.message.id == message_id
    reaction = await self.bot.wait_for("reaction_add", check=check)
    return reaction[0]

  async def check_reaction_to_genre(self, ctx, message_id):
    timeout = time.time() + reaction_timeout
    while time.time() < timeout:
      genre_emoji = await self.wait_for_reaction(ctx, message_id)
      for key in GH.genre_react_emojis:
        if GH.genre_react_emojis[key] == str(genre_emoji):
          return {"valid": True, "genre": key}
    return {"valid": False}

  #used out of here
  def channel_is_not_okay(self, ctx):
    return(str(ctx.channel) not in channel_names)
  
  async def get_error_message(self, ctx):
    member = ctx.author
    member_name = await get_display_name(ctx, member)
    return f"Sorry {member_name}, something went wrong with your bingo command, please try again. If the issue persists, contact <@667758079403753505>."

  async def validate_goosie(self, ctx, member):
    if ctx.author.name != "seriousgoosie":
      await ctx.send(f"...You're not Goosie... <:eyes_sus:1451176065673203774>")
      return
    if member == None:
      await ctx.send("Goosie, you need to tag a user on this server you know, how else will **I** know ?")
      return
    badge = GH.bought_goosie_coffee(member.name)
    await ctx.send(f"Congrats to {member} ! You've won the {badge.discord_name} badge, for buying goosie a ☕")

  async def print_item_list(self, ctx, print_type, member=None):
    timeout = time.time() + action_timeout
    if print_type not in ["book", "badge"]:
      message = await self.get_error_message(ctx)
      await ctx.send(message)
      return
    if print_type == "book":
      member_name = await get_display_name(ctx, member)
      await ctx.send(f"Here is the list of books read by **{member_name}** so far this year :\n\n")
      list_items = GH.get_user_books(member)
    elif print_type == "badge":
      await ctx.send(f"Here is the badges descriptions :\n\n")
      list_items = remake_badge_list(GH.get_all_active_badges())
    else:
      print("neither badge nor books")
      return
    
    page_nb = 1
    nb_item_per_page = 15
    nb_total_pages = max(math.ceil(len(list_items)/nb_item_per_page), 1)
    message = ""

    while time.time() < timeout:
      first_item = nb_item_per_page*(page_nb-1)
      last_item = first_item + nb_item_per_page
      if page_nb == nb_total_pages:
        last_item = len(list_items)
      items_in_page = list_items[first_item: last_item]

      message = await print_item_page(ctx, items_in_page, page_nb, nb_total_pages, message, print_type)
      reaction = await self.wait_for_reaction(ctx, message.id)
      emoji_reaction = str(reaction)
      if emoji_reaction == self.prev_emoji:
        page_nb -= 1
      if emoji_reaction == self.next_emoji:
        page_nb += 1
      page_nb = page_nb%nb_total_pages
      if page_nb == 0:
        page_nb = nb_total_pages
      await message.remove_reaction(self.next_emoji, ctx.author)
      await message.remove_reaction(self.prev_emoji, ctx.author)

  async def show_user_badges(self, ctx, member):
    (bingo_badges, special_badges, planktonn_badges) = GH.get_user_badges(member.name)
    member_name = await get_display_name(ctx, member)
    message_content = f"Here are the bingo board badges won by **{member_name}** :\n"
    if len(bingo_badges) != 0 :
      message_content += "#"
    for badge in bingo_badges:
      message_content += f" {badge.discord_name} "
    message_content += f"\n\nHere are their super special squirrel badges :\n"
    if len(special_badges) != 0 :
      message_content += "#"
    for badge in special_badges:
      message_content += f" {badge.discord_name} "
    message_content += f"\n\nAnd here are their PB List badges (designed by the wonderful Plankton!) :\n"
    if len(planktonn_badges) != 0 :
      message_content += "#"
    for badge in planktonn_badges:
      message_content += f" {badge.discord_name} "
    message_content += f"\n\nFor info specific to bingo cards, use\n   **!cardinfo @username**.\nFor info on books read, use\n   **!books @username**.\nFor explanations on what each badge represents, use\n   **!badges**"
    await ctx.send(message_content)

  async def show_user_board_info(self, ctx, member, genre):
    member_name = await get_display_name(ctx, member)
    await ctx.send(f"Here is the card info for **{member_name}** for the {genre} board :\n")
    lines = GH.get_card_info(member.name, genre)
    for i in range(len(lines)):
      filename = f"./images/boards/stamped/{genre}/{i+1}/{genre}_{i+1}_{lines[i]}.png"
      await ctx.send(file=discord.File(filename))

  async def determine_genre(self, ctx, action="", member=None):
    if action == "show_board":
      timeout = time.time() + action_timeout
    else:
      timeout = time.time() + reaction_timeout
    message = await ask_genre(ctx)
    while time.time() < timeout:
      reaction = await self.check_reaction_to_genre(ctx, message.id)
      if reaction["valid"]:
        genre = reaction["genre"]
        if action == "show_board":
          await self.show_user_board_info(ctx, member, genre)
        else:
          return genre

  async def bingo_message(self, ctx, badge, cancel=False):
    member = ctx.author
    member_name = await get_display_name(ctx, member)
    genrename = badge.name[6:] 
    if cancel:
      match badge.name:
        case "main":
          message = f"Okay **{member_name}** I have successfully cancelled your {badge.discord_name} bingo"
        case _:
          message = f"Okay **{member_name}** I have successfully cancelled your {badge.discord_name} {genrename} bingo"
      await ctx.send(message)
    else:
      match badge.name:
        case "main":
          message = f"Congrats to **{member_name}** on your {badge.discord_name} bingo 🎉"
        case _:
          message = f"Congrats to **{member_name}** on your {badge.discord_name} {genrename} bingo 🎉"
      await ctx.send(message)
  
  async def check_participation(self, ctx):
    member = ctx.author
    new_badge = GH.give_participation_badge(member.name)
    if new_badge != "":
      member_name = await get_display_name(ctx, member)
      await ctx.send(f"Congratulations **{member_name}**! You've won this quarter's participation badge {new_badge.discord_name} !")

  async def ask_which_prompt(self, ctx, genrename):
    member = ctx.author
    member_name = await get_display_name(ctx, member)
    if genrename == "main":
      nb_total_prompts = 25
    else:
      nb_total_prompts = 9
    message_content = f"Okay **{member_name}** sooooo... What prompt are we talking about ? Respond with the corresponding number please (you can say multiple at once, but make sure you separate them with a comma like 1,3,4 for instance) :\n"
    await ctx.send(message_content)
    lines = GH.get_card_info(member.name, genrename)
    for i in range(len(lines)):
      filename = f"./images/boards/stamped/{genrename}/{i+1}/{genrename}_{i+1}_{lines[i]}.png"
      await ctx.send(file=discord.File(filename))
    return nb_total_prompts

  async def check_prompt_answer(self, ctx, genrename, cancel=False):
    timeout = time.time() + action_timeout
    nb_total_prompts = await self.ask_which_prompt(ctx, genrename)
    member = ctx.author
    member_name = await get_display_name(ctx, member)
    while time.time() < timeout:
      response_msg = await self.wait_for_message(ctx)
      response_msg_split = response_msg.split(",")
      for res in response_msg_split:
        try:
          prompt_nb = int(res)
          if prompt_nb > 0 and prompt_nb <= nb_total_prompts:
            if cancel:
              prompt_description = GH.cancel_prompt(member.name, genrename, prompt_nb)
              if prompt_description != "":
                await ctx.send(f"Okay **{member_name}**, I have successfully cancelled box n°{prompt_nb} {prompt_description}")
                await GH.check_every_genre_badge(ctx, member.name)
            else:
              prompt_description = GH.validate_prompt(member.name, genrename, prompt_nb)
              if prompt_description != "":
                await ctx.send(f"Congrats to **{member_name}** on validating box n°{prompt_nb} {prompt_description} !")
                await GH.check_every_genre_badge(ctx, member.name)
          await GH.check_card_full(ctx, member.name, genrename)
          await self.check_participation(ctx)
        except ValueError as v:
          if '!' in response_msg:
            return

  async def handle_importing_book_data(self, ctx, pb_name=""):
    try:
      member = ctx.author
      member_name = await get_display_name(ctx, member)
      await ctx.send(f"No problem **{member_name}** ! Don't fret, but this might take a few minutes. Especially if you've read a lot this year :smirk: ")
      import_res = await GH.import_books(member.name, pb_name)
      if import_res == "invalid":
        await ctx.send(f"Sorry **{member_name}**, I need a valid pb username. You need to specify it after the command like\n'!pbimport my_pb_username'\n Make sure you take cap letters into account. Once you've done it, you don't have to say it again and can use the command alone :)")
      elif import_res == "":
        await ctx.send(f"Sorry I did not find any books for {pb_name}. If there should be any, check you put in the right pb username. If you did and it still does not work, contact <@667758079403753505> for help.")
      else:
        list_res = await GH.check_list_badges(member.name)
        await GH.check_books_read_badge(ctx, member.name, len(import_res[1]))
        GH.give_participation_badge(member.name)
        await GH.save_user_points(member.name, pb_name)
        if len(list_res) != 0:
          for badge in list_res:
            await ctx.send(f"Congrats {member_name} ! You've won the {badge.discord_name} badge !")
        await self.print_item_list(ctx, "book", member)
    except Exception as e:
      print(e)
      await ctx.send(f"Sorry {member_name}, something went wrong with your pbimport command, please try again. If the issue persists, contact Valouz.")

