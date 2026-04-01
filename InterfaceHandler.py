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


class InterfaceHandler:
  def __init__(self, bot):
    self.next_emoji = "▶️"
    self.prev_emoji = "◀️"
    self.bot = bot
    
  def channel_is_not_okay(self, ctx):
    return(str(ctx.channel) not in channel_names)
  
  def get_genre_from_channel(self, ctx):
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

  def remake_badge_list(self, list_items):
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
        new_badge = Badge(0, "number_read", new_discord_name, 1, "Read over 5/10/25/50/100 books");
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

  async def ask_genre(self, ctx):
    message_content = f"Okay {ctx.author.name} sooooo... What type are we talking about ? React with the corresponding emoji please :\n"
    for key in GH.genre_react_emojis:
      message_content += GH.genre_react_emojis[key] + " : " + key + "\n"
    pick_genre_message = await ctx.send(message_content)
    for key in GH.genre_react_emojis:
      await pick_genre_message.add_reaction(GH.genre_react_emojis[key])
    return pick_genre_message

  async def ask_which_prompt(self, ctx, genrename):
    if genrename == "main":
      nb_total_prompts = 25
    else:
      nb_total_prompts = 9
    message_content = f"Okay **{ctx.author.name}** sooooo... What prompt are we talking about ? Respond with the corresponding number please (you can say multiple at once, but make sure you separate them with a comma like 1,3,4 for instance) :\n"
    await ctx.send(message_content)
    lines = GH.get_card_info(ctx.author.name, genrename)
    for i in range(len(lines)):
      filename = f"./images/boards/stamped/{genrename}/{i+1}/{genrename}_{i+1}_{lines[i]}.png"
      await ctx.send(file=discord.File(filename))
    return nb_total_prompts

  async def print_item_list(self, ctx, list_items, print_type, username=""):
    timeout = time.time() + 60 * 2
    page_nb = 1
    nb_item_per_page = 15
    nb_total_pages = max(math.ceil(len(list_items)/nb_item_per_page), 1)
    message = ""
    if print_type == "book":
      await ctx.send(f"Here is the list of books read by **{username}** so far this year :\n\n")
    if print_type == "badge":
      # grouped_list_items = []
      # list_indexes = list(range(len(list_items)))
      # while len(list_indexes) != 0:
      #   i = list_indexes[0];
      #   if "bingo" in list_items[i].name:
      #     type_bingo = list_items[i].name[0:-5]
      #     every_type_item = [x for x in list_items if type_bingo in x.name]
      #     new_discord_name = ''
      #     for item in every_type_item:
      #       new_discord_name += item.discord_name
      #       item_index = list_items.index(item)
      #       list_indexes.remove(item_index)
      #     new_badge = Badge(0, type_bingo, new_discord_name, 1, "bingo/fullcard in " + list_items[i].description)
      #     grouped_list_items.append(new_badge)
      #   elif "testing" in list_items[i].name:
      #     type_bingo = list_items[i].name[0:-5]
      #     every_type_item = [x for x in list_items if "testing" in x.name]
      #     new_discord_name = ''
      #     for item in every_type_item:
      #       new_discord_name += item.discord_name
      #       item_index = list_items.index(item)
      #       list_indexes.remove(item_index)
      #     new_badge = Badge(0, "testing", new_discord_name, 1, "Helped test/design the bot");
      #     grouped_list_items.append(new_badge)
      #   elif "_read" in list_items[i].name:
      #     every_type_item = [x for x in list_items if "_read" in x.name]
      #     new_discord_name = ''
      #     for item in every_type_item:
      #       new_discord_name += item.discord_name
      #       item_index = list_items.index(item)
      #       list_indexes.remove(item_index)
      #     new_badge = Badge(0, "number_read", new_discord_name, 1, "Read over 5/10/25/50/100 books");
      #     grouped_list_items.append(new_badge)
      #   elif "planktonn_" in list_items[i].name:
      #     type_badge = list_items[i].name[9:-6]
      #     print(type_badge)
      #     every_type_item = [x for x in list_items if type_badge in x.name]
      #     new_discord_name = ''
      #     if "bronze" not in list_items[i].name:
      #       bronze = every_type_item[2]
      #       gold = every_type_item[0]
      #       every_type_item[0] = bronze
      #       every_type_item[2] = gold
      #     for item in every_type_item:
      #       new_discord_name += item.discord_name
      #       item_index = list_items.index(item)
      #       list_indexes.remove(item_index)
      #     new_badge = Badge(0, type_badge, new_discord_name, 1, "Read over 5/10/15 " + list_items[i].description)
      #     grouped_list_items.append(new_badge)
      #   else:
      #     grouped_list_items.append(list_items[i])
      #     list_indexes.remove(i)
      # list_items = grouped_list_items
      await ctx.send(f"Here is the badges descriptions :\n\n")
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

  async def show_user_badges(self, ctx, user_name):
    (bingo_badges, special_badges, planktonn_badges) = GH.get_user_badges(user_name)
    message_content = f"Here are the bingo badges won by **{user_name}** :\n"
    if len(bingo_badges) != 0 :
      message_content += "#"
    for badge in bingo_badges:
      message_content += f" {badge.discord_name} "
    message_content += f"\n\nHere are their super special squirrel badges :\n"
    if len(special_badges) != 0 :
      message_content += "#"
    for badge in special_badges:
      message_content += f" {badge.discord_name} "
    message_content += f"\n\nHere are their Planktonn designed badges :\n"
    if len(planktonn_badges) != 0 :
      message_content += "#"
    for badge in planktonn_badges:
      message_content += f" {badge.discord_name} "
    message_content += f"\n\nIf you want more infos specific to bingo cards, use **!cardinfo**.\nIf you want infos on books read, use **!books**.\nIf you want explanations on the badges' significance, use **!badges**"
    await ctx.send(message_content)
    
  async def check_reaction_to_genre(self, ctx, message_id):
    timeout = time.time() + 60*1
    while time.time() < timeout:
      genre_emoji = await self.wait_for_reaction(ctx, message_id)
      for key in GH.genre_react_emojis:
        if GH.genre_react_emojis[key] == str(genre_emoji):
          return {"valid": True, "genre": key}
    return {"valid": False}
  
  async def show_user_board_info(self, ctx, user_name, genre):
    await ctx.send(f"Here is the card info for {user_name} for the {genre} board :\n")
    lines = GH.get_card_info(user_name, genre)
    for i in range(len(lines)):
      filename = f"./images/boards/stamped/{genre}/{i+1}/{genre}_{i+1}_{lines[i]}.png"
      await ctx.send(file=discord.File(filename))
      
  async def determine_genre(self, ctx):
    genre = self.get_genre_from_channel(ctx)
    if genre == "":
      message = await self.ask_genre(ctx)
      timeout = time.time() + 60*1
      while time.time() < timeout:
        reaction = await self.check_reaction_to_genre(ctx, message.id)
        if reaction["valid"]:
          return reaction["genre"]
      return ""
    else:
      return genre
