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
thumbs_up_emoji = "👍"
thumbs_down_emoji = "👎"
action_timeout = 60*2
reaction_timeout = 60*1

GH = GameHandler()

def remakeBadgeList(list_items):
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
      new_badge = Badge(0, type_bingo, new_discord_name, 1, "bingo/fullboard in " + list_items[i].description)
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
    elif "participation" in list_items[i].name:
      type_bingo = list_items[i].name[0:-5]
      every_type_item = [x for x in list_items if "participation" in x.name]
      new_discord_name = ''
      for item in every_type_item:
        new_discord_name += item.discord_name
        item_index = list_items.index(item)
        list_indexes.remove(item_index)
      new_badge = Badge(0, "participation", new_discord_name, 1, "Participated in the first/second/third quarter of 2026");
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

async def printItemPage(ctx, items, page_nb, nb_total_pages, old_message, print_type):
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

async def getDisplayName(ctx, user):
  member = await ctx.guild.fetch_member(user.id)
  if member.nick != None:
    return member.nick
  else:
    return user.display_name

async def askGenre(ctx):
  member = ctx.author
  member_name = await getDisplayName(ctx, member)
  message_content = f"Okay **{member_name}** sooooo... What type are we talking about ? React with the corresponding emoji please :\n"
  for key in GH.genre_react_emojis:
    message_content += GH.genre_react_emojis[key] + " : " + key + "\n"
  pick_genre_message = await ctx.send(message_content)
  for key in GH.genre_react_emojis:
    await pick_genre_message.add_reaction(GH.genre_react_emojis[key])
  return pick_genre_message

async def askWhichPrompt(ctx, genrename):
  member = ctx.author
  member_name = await getDisplayName(ctx, member)
  if genrename == "main":
    nb_total_prompts = 25
  else:
    nb_total_prompts = 9
  message_content = f"Okay **{member_name}** sooooo... What prompt are we talking about ? Respond with the corresponding number please (you can say multiple at once, but make sure you separate them with a comma like 1,3,4 for instance) :\n"
  await ctx.send(message_content)
  lines = GH.getCardInfo(member.name, genrename)
  for i in range(len(lines)):
    filename = f"./images/boards/stamped/{genrename}/{i+1}/{genrename}_{i+1}_{lines[i]}.png"
    await ctx.send(file=discord.File(filename))
  return nb_total_prompts

class InterfaceHandler:
  def __init__(self, bot):
    self.next_emoji = "▶️"
    self.prev_emoji = "◀️"
    self.bot = bot

  #use bot
  async def waitForMessage(self, ctx):
    def check(msg):
      return msg.author == ctx.author
    msg = await self.bot.wait_for("message", check=check)
    return msg.content

  async def waitForReaction(self, ctx, message_id):
    def check(reaction, user):
      return user == ctx.author and reaction.message.id == message_id
    reaction = await self.bot.wait_for("reaction_add", check=check)
    return reaction[0]

  async def checkReactionToGenre(self, ctx, message_id):
    timeout = time.time() + reaction_timeout
    while time.time() < timeout:
      genre_emoji = await self.waitForReaction(ctx, message_id)
      for key in GH.genre_react_emojis:
        if GH.genre_react_emojis[key] == str(genre_emoji):
          return {"valid": True, "genre": key}
    return {"valid": False}

  #used out of here
  async def getErrorMessage(self, ctx):
    member = ctx.author
    member_name = await getDisplayName(ctx, member)
    return f"Sorry **{member_name}**, something went wrong with your command, please try again. If the issue persists, contact <@667758079403753505>."

  async def validateGoosie(self, ctx, member):
    if ctx.author.name != "seriousgoosie":
      await ctx.send(f"...You're not Goosie... <:eyes_sus:1451176065673203774>")
      return
    if member == None:
      await ctx.send("Goosie, you need to tag a user on this server you know, how else will **I** know ?")
      return
    badge = GH.boughtGoosieCoffee(member.name)
    await ctx.send(f"Congrats to {member} ! You've won the {badge.discord_name} badge, for buying goosie a ☕")

  async def printItemList(self, ctx, print_type, member=None):
    timeout = time.time() + action_timeout
    if print_type not in ["book", "badge"]:
      message = await self.getErrorMessage(ctx)
      await ctx.send(message)
      return
    if print_type == "book":
      member_name = await getDisplayName(ctx, member)
      await ctx.send(f"Here is the list of books read by **{member_name}** so far this year :\n\n")
      list_items = GH.getMemberBooks(member)
    elif print_type == "badge":
      await ctx.send(f"Here is the badges descriptions :\n\n")
      list_items = remakeBadgeList(GH.getAllActiveBadges())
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

      message = await printItemPage(ctx, items_in_page, page_nb, nb_total_pages, message, print_type)
      reaction = await self.waitForReaction(ctx, message.id)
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

  async def printSuggestionList(self, ctx, prompts):
    timeout = time.time() + action_timeout
    genres = list(prompts.keys())
    genre_page = genres[0]
    nb_genres = len(genres)
    genre_index = 0
    message = None
    while time.time() < timeout:
      prompt_list = prompts[genre_page]
      message_content = f"Here are the pb lists and quest related to the __{genre_page}__ board :\n\n"
      if len(prompt_list) == 0:
        message_content += f"  There aren't any lists or quests related to the __{genre_page}__ board... That I know of..."
      else:
        for prompt in prompt_list:
          message_content += f"- **{prompt['description']}** : <{prompt['lists']}>\n"
      if message == None:
        message = await ctx.send(message_content)
      else:
        await message.edit(content=message_content)
      await message.add_reaction(prev_emoji)
      await message.add_reaction(next_emoji)
      reaction = await self.waitForReaction(ctx, message.id)
      emoji_reaction = str(reaction)
      if emoji_reaction == self.prev_emoji:
        genre_index -= 1
      if emoji_reaction == self.next_emoji:
        genre_index += 1
      genre_index = genre_index%nb_genres
      genre_page = genres[genre_index]
      await message.remove_reaction(self.next_emoji, ctx.author)
      await message.remove_reaction(self.prev_emoji, ctx.author)

  async def printHallOfFame(self, ctx, fame_hall):
    genres = list(fame_hall.keys())
    for item in genres:
      full = fame_hall[item][0]
      full_badge = fame_hall[item][1]
      bingo = fame_hall[item][2]
      bingo_badge = fame_hall[item][3]
      message = f"{full_badge.discord_name} People who's {item} board is full :\n"
      for user in full:
        members = await ctx.guild.query_members(query=user['name'])
        if len(members) > 0:
          member = members[0]
          display_name = await getDisplayName(ctx, member)
          message += f"- {display_name}\n"
      message += f"{bingo_badge.discord_name} People who have a bingo on the {item} board :\n"
      for user in bingo:
        members = await ctx.guild.query_members(query=user['name'])
        if len(members) > 0:
          member = members[0]
          display_name = await getDisplayName(ctx, member)
          message += f"- {display_name}\n"
      await ctx.send(message)
      message = ""

  async def showUserBadges(self, ctx, member):
    (res_badges, planktonn_badges) = GH.getMemberBadges(member.name)
    member_name = await getDisplayName(ctx, member)
    years = list(res_badges.keys())
    year_page = years[0]
    year_index = 0
    nb_years = len(years)
    timeout = time.time() + reaction_timeout
    message = None
    while time.time() < timeout:
      bingo_badges = res_badges[year_page]["bingo_badges"]
      special_badges = res_badges[year_page]["special_badges"]
      message_content = f"Here are the bingo board badges won by **{member_name}** in the year __{year_page}__ :\n"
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
      message_content += f"\n\nFor info specific to bingo boards, use\n   **!boardinfo @username**.\nFor info on books read, use\n   **!books @username**.\nFor explanations on what each badge represents, use\n   **!badges**"
      if message == None:
        message = await ctx.send(message_content)
      else:
        await message.edit(content=message_content)
      if nb_years == 1:
        return
      await message.add_reaction(prev_emoji)
      await message.add_reaction(next_emoji)
      reaction = await self.waitForReaction(ctx, message.id)
      emoji_reaction = str(reaction)
      if emoji_reaction == self.prev_emoji:
        year_index -= 1
      if emoji_reaction == self.next_emoji:
        year_index += 1
      year_index = year_index%nb_years
      year_page = years[year_index]
      await message.remove_reaction(self.next_emoji, ctx.author)
      await message.remove_reaction(self.prev_emoji, ctx.author)

  async def showUserBoardInfo(self, ctx, member, genrename):
    member_name = await getDisplayName(ctx, member)
    await ctx.send(f"Here is the **{genrename}** board info for **{member_name}** :\n")
    lines = GH.getCardInfo(member.name, genrename)
    for i in range(len(lines)):
      filename = f"./images/boards/stamped/{genrename}/{i+1}/{genrename}_{i+1}_{lines[i]}.png"
      await ctx.send(file=discord.File(filename))

  async def determineGenre(self, ctx, action="", member=None, delete_message=False):
    if action == "show_board":
      timeout = time.time() + action_timeout
    else:
      timeout = time.time() + reaction_timeout
    message = await askGenre(ctx)
    while time.time() < timeout:
      reaction = await self.checkReactionToGenre(ctx, message.id)
      if reaction["valid"]:
        genre = reaction["genre"]
        if action == "show_board":
          await self.showUserBoardInfo(ctx, member, genre)
        else:
          if delete_message:
            await message.delete()
          return genre

  async def bingoMessage(self, ctx, badge, cancel=False):
    member = ctx.author
    member_name = await getDisplayName(ctx, member)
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
  
  async def alreadyDid(self, ctx):
    member_name = await getDisplayName(ctx, ctx.author)
    await ctx.send(f"You already did that {member_name} ;)")
  
  async def checkParticipation(self, ctx):
    member = ctx.author
    new_badge = GH.giveParticipationBadge(member.name)
    if new_badge != None:
      member_name = await getDisplayName(ctx, member)
      await ctx.send(f"Congratulations **{member_name}**! You've won this quarter's participation badge {new_badge.discord_name} !")

  async def checkPromptAnswer(self, ctx, genrename, cancel=False):
    timeout = time.time() + action_timeout
    nb_total_prompts = await askWhichPrompt(ctx, genrename)
    member = ctx.author
    member_name = await getDisplayName(ctx, member)
    while time.time() < timeout:
      response_msg = await self.waitForMessage(ctx)
      response_msg_split = response_msg.split(",")
      for res in response_msg_split:
        try:
          prompt_nb = int(res)
          if prompt_nb > 0 and prompt_nb <= nb_total_prompts:
            if cancel:
              prompt_description = GH.cancelPrompt(member.name, genrename, prompt_nb)
              if prompt_description != None:
                await ctx.send(f"Okay **{member_name}**, I have successfully cancelled box n°{prompt_nb} *__{prompt_description}__*")
                every_genre_res = GH.checkEveryGenreBadge(member.name)
                if every_genre_res != None:
                  await ctx.send(every_genre_res)
            else:
              prompt_description = GH.validatePrompt(member.name, genrename, prompt_nb)
              if prompt_description != None:
                await ctx.send(f"Congrats to **{member_name}** on validating box n°{prompt_nb} *__{prompt_description}__* !")
                every_genre_res = GH.checkEveryGenreBadge(member.name)
                if every_genre_res != None:
                  await ctx.send(every_genre_res)
          await GH.checkCardFull(ctx, member.name, genrename)
          await self.checkParticipation(ctx)
        except ValueError as v:
          if '!' in response_msg:
            return

  async def handleImportingBookData(self, ctx, pb_name=""):
    member = ctx.author
    member_name = await getDisplayName(ctx, member)
    await ctx.send(f"No problem **{member_name}** ! Don't fret, but this might take a few minutes. Especially if you've read a lot this year :smirk: ")
    import_res = await GH.importBooks(member.name, pb_name)
    if import_res == "invalid":
      await ctx.send(f"Sorry **{member_name}**, I need a valid pb username. You need to specify it after the command like\n**!pbimport my_pb_username**\n Make sure you take cap letters into account. Once you've done it, you don't have to say it again and can use the command alone :)")
    elif import_res == None:
      await ctx.send(f"Sorry I did not find any books for {pb_name}. If there should be any, check you put in the right pb username. If you did and it still does not work, contact <@667758079403753505> for help.")
    else:
      list_res = await GH.checkListBadges(member.name)
      check_read_res = GH.checkBooksReadBadge(member.name, len(import_res))
      if check_read_res != None:
        read_badge = check_read_res[0]
        nb_threshold = check_read_res[1]
        await ctx.send(f"Congratulations **{member_name}**! You've won the {read_badge.discord_name} badge for reading over {nb_threshold} books !")
      await self.checkParticipation(ctx)
      await GH.checkCurrentReadsBadge(member.name, pb_name)
      if len(list_res) != 0:
        for badge in list_res:
          await ctx.send(f"Congrats {member_name} ! You've won the {badge.discord_name} badge !")
      await self.printItemList(ctx, "book", member)

  async def respondToThankYou(self, channel, member):
    GH.addThanks(member)
    member_name = await getDisplayName(channel, member)
    await channel.send(f"You're welcome **{member_name}** !")
    
  async def welcomeNewUser(self, ctx, member):
    channel = None
    if str(ctx.guild) == "My beautiful harem":
      channel = ctx.guild.get_channel(1494638890152235019)
      role = discord.utils.get(channel.guild.roles, name="test")
    elif str(ctx.guild) == "PBPBot":
      channel = ctx.guild.get_channel(1494668701000143039)
      role = discord.utils.get(channel.guild.roles, name="test")
    elif str(ctx.guild) == "Book Bingo with the Gaggle":
      channel = ctx.guild.get_channel()
      role = discord.utils.get(channel.guild.roles, name="gosling")
    if channel != None:
      member_name = getDisplayName(channel, member)
      await member.add_role(role)
      await channel.send(f"Welcome {member_name} !")
