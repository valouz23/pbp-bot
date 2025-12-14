import math
from data.DataHandler import DataHandler
from Scraper import Scraper

thumbs_up_emoji = "👍"
thumbs_down_emoji = "👎"
next_emoji = "▶️"
prev_emoji = "◀️"
check_emoji = "✅"
x_emoji = "❌"
o_emoji = "⭕"

list_card_prompts = {
  "main": [
    "Rate a book 5 stars",
    "From J&Ls favourites shelves",
    "Special event badge",
    "From a list someone else made",
    "Read in the place it was inspired by",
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
    "Japanese Fiction",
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

DH = DataHandler()
Scraper = Scraper()

class GameHandler:
  def __init__(self):
    genres_data = DH.basic_select("*", "genre")
    self.genres = genres_data
    self.genre_react_emojis = {
      "main": "\N{Trophy}",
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

  def save_bingo(self, username, genrename, type_bingo):
    user = DH.get_user(username)
    badge = DH.get_badge(genrename + "_" + type_bingo)
    where_clause = f"user_id = '{user.id}' AND badge_id = '{badge.id}'"
    user_badge = DH.where_select("*", "user_badges", where_clause)
    if len(user_badge) == 0:
      DH.basic_insert("user_badges", "(user_id, badge_id)", f"({user.id}, {badge.id})")
    match genrename:
      case "main":
        message = f"Congrats on your {badge.discord_name} {type_bingo}"        
      case "smut":
        message = f"Congrats on your {badge.discord_name} {genrename} {type_bingo}... you naughty lil' human :spankpeach:"
      case _:
        message = f"Congrats on your {badge.discord_name} {genrename} {type_bingo}"
    return message
  
  def cancel_bingo(self, username, genrename, type_bingo):
    user = DH.get_user(username)
    genre = DH.get_genre(genrename)
    badge = DH.get_badge(genre.name + "_" + type_bingo)
    where_clause = f"user_id = '{user.id}' AND badge_id = '{badge.id}'"
    DH.basic_delete("user_badges", where_clause)
    if genre == "main":
      message = f"Your {badge.discord_name} {type_bingo} has been cancelled :)"
    else:
      message = f"Your {badge.discord_name} {genre.name} {type_bingo} has been cancelled :)"
    return message

  def has_bingo(self, username, genre):
    user = DH.get_user(username)
    badge = DH.get_badge(genre.name + "_bingo")
    user_badges = DH.where_select("*", "user_badges", f"user_id = '{user.id}' AND badge_id = '{badge.id}'")
    return(len(user_badges)>0)
  
  def has_prompt(self, user, prompt):
    user_prompts = DH.where_select("*", "user_prompts", f"user_id = '{user.id}' AND prompt_id = '{prompt.id}'")
    return(len(user_prompts)>0)

  def get_card_info(self, username, genrename):
    genre = DH.get_genre(genrename)
    prompts = DH.get_prompts(genre)
    user = DH.get_user(username)
    example = [("5 stars", True), ("1 star", False)]
    message_content = f"=======================================================\nHere are the state of {user.name}'s {self.genre_react_emojis[genre.name]} {genre.name} card :\n"
    for prompt in prompts:
      if self.has_prompt(user, prompt):
        message_content += f"{x_emoji} "
      else:
        message_content += f"{o_emoji} "
      message_content += f"{prompt.description}\n"
    return message_content

  def validate_prompt(self, username, genrename, prompt_rank):
    user = DH.get_user(username)
    genre = DH.get_genre(genrename)
    prompt = DH.get_prompt(genre, prompt_rank)
    DH.basic_insert("user_prompts", "(user_id, prompt_id)", f"('{user.id}', '{prompt.id}')")
    return(f"Congrats on validating {prompt.description} !")

  def cancel_prompt(self, username, genrename, prompt_rank):
    user = DH.get_user(username)
    genre = DH.get_genre(genrename)
    prompt = DH.get_prompt(genre, prompt_rank)
    where_clause = f"user_id = '{user.id}' AND prompt_id = '{prompt.id}'"
    DH.basic_delete("user_prompts", where_clause)
    return(f"I have successfully cancelled {prompt.description} prompt")

  def get_user_badges(self, username):
    user = DH.get_user(username)
    badges = DH.get_user_badges(user)
    active_bingo_badges=[]
    active_special_badges=[]
    for badge in badges:
      if badge.is_active:
        if "bingo" in badge.name or "fullcard" in badge.name:
          active_bingo_badges.append(badge)
        else:
          active_special_badges.append(badge)
    return (active_bingo_badges, active_special_badges)

  def get_user_books(self, username):
    user = DH.get_user(username)
    books = DH.get_user_books(user)
    return books

  def check_genre_emoji(self, emoji):
    genre = ""
    for key in self.genre_react_emojis:
      if self.genre_react_emojis[key] == str(emoji):
        genre = key
    return genre
    
  async def import_books(self, username, pb_name):
    user = DH.get_user(username)
    if user.pb_name == "" and pb_name == "":
      message = "Sorry, I need a valid pb username. Make sure you took cap letters into account."
      books = []
    else:
      if pb_name != "":
        books = await Scraper.get_books_of_user_and_save_them(pb_name)
        DH.basic_update("user", f"pb_name = '{pb_name}'", f"id = {user.id}")        
      else:
        books = await Scraper.get_books_of_user_and_save_them(user.pb_name)
      if books == []:
        return("Sorry I did not find any books for that user. If there should be any, check you put in the right pb username. If you did and it still does not work, contact Valouz for help.")
      already_stored_data = DH.get_user_books(user)
      for book in already_stored_data:
        if book not in books:
          where_clause = f"user_id = '{user.id}' AND book_id = '{book.id}'"
          DH.basic_delete("user_books", where_clause)
      for book in books:
        if book not in already_stored_data:
          DH.basic_insert("user_books", "(user_id, book_id)", f"('{user.id}','{book.id}')")
      message = "Yay I got all the info ! Check out the list of books you've read this year !"
    return(message, len(books))

  async def ask_genre(self, ctx):
    message_content = "Sooooo... What type are we talking about ? React with the corresponding emoji please :\n"
    for key in self.genre_react_emojis:
      message_content += self.genre_react_emojis[key] + " : " + key + "\n"
    pick_genre_message = await ctx.send(message_content)
    for key in self.genre_react_emojis:
      await pick_genre_message.add_reaction(self.genre_react_emojis[key])
 
  async def ask_main_or_genre(self, ctx, bot):
    message = await ctx.send("Soooooo we talking main card ? Thumbs up for main, Thumbs down for genre please")
    await message.add_reaction(thumbs_up_emoji)
    await message.add_reaction(thumbs_down_emoji)

    def check(reaction, user):
      return user == ctx.author
    reaction = await bot.wait_for("reaction_add", check=check)
    emoji_reaction = reaction[0]
    return (str(emoji_reaction) == thumbs_up_emoji)    

  async def ask_which_prompt(self, ctx, genrename):
    genre = DH.get_genre(genrename)
    user = DH.get_user(ctx.author.name)
    prompt_list = DH.get_prompts(genre)
    nb_total_prompts = len(prompt_list)
    modulo = int(math.sqrt(nb_total_prompts))
    message_content = "Sooooo... What prompt are we talking about ? Respond with the corresponding number please :\n"
    for prompt in prompt_list:
      message_content += f"\n{prompt.rank} - {prompt.description}"
      if self.has_prompt(user, prompt):
        message_content += " " + check_emoji
    await ctx.send(message_content)
    return nb_total_prompts

  async def print_book_page(self, ctx, bot, username, books, page_nb, nb_total_pages, modulo, old_message):
    message_content = f"Here is the list of books read by {username} so far this year :\n\n"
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
    
  async def check_books_read_badge(self, ctx, username, nb_read):
    if nb_read < 5:
      return ""
    user = DH.get_user(username)    
    if nb_read >= 100:
      badge_type = "ruby"
      number_threshold = 100
    else:
      if nb_read >= 50:
        badge_type = "sapphire"
        number_threshold = 50
      else:
        if nb_read >= 25:
          badge_type = "emerald"
          number_threshold = 25
        else:
          if nb_read >= 10:
            badge_type = "diamond"
            number_threshold = 10
          else:
            badge_type = "gold"
            number_threshold = 5
    new_badge = DH.get_badge(badge_type + "_read")
    user_badges = DH.get_user_badges(user)
    current_badges = []
    for item in user_badges:
      if "_read" in item.name:
        current_badges.append(item)
    if new_badge not in current_badges:
      for current_badge in current_badges:
        DH.take_badge_from_user(user, current_badge)
      DH.give_badge_to_user(user, new_badge)
      await ctx.send(f"Congratulations ! You've won the {new_badge.discord_name} badge for reading over {number_threshold} books !")
  
  async def check_participation_badge(self, ctx, username, nb_read):
    if nb_read > 0:
      user = DH.get_user(username)
      badge = DH.get_badge("participation")
      new_badge = DH.give_badge_to_user(user, badge)
      if new_badge:
        await ctx.send(f"Congratulations ! You've won the {badge.discord_name} participation badge for importing your reading data to pb !")
    
  async def check_every_genre_badge(self, ctx, username):
    user = DH.get_user(username)
    badge = DH.get_badge("every_genre")
    where_clause = f"user_id = '{user.id}' AND badge_id = '{badge.id}'"
    user_badge = DH.where_select("*", "user_badges", where_clause)
    if len(user_badge) != 0:
      return
    genre_ids_from_prompts = []
    prompts = DH.get_user_prompts(user)
    for item in prompts:
      if item.genre_id not in genre_ids_from_prompts:
        genre_ids_from_prompts.append(item.genre_id)
    
    genres_without_main = self.genres
    for item in genres_without_main:
      if item[1] == "main":
        genres_without_main.remove(item)
    for genre in genres_without_main:
      if genre[0] not in genre_ids_from_prompts:
        return
    DH.basic_insert("user_badges", "(user_id, badge_id)", f"({user.id}, {badge.id})")
    await ctx.send(f"Congratulations ! You've won the {badge.discord_name} badge for checking a box in every genre !")    

  def give_testing_badge(self, username):
    user = DH.get_user(username)
    if username == "valouzpepouze" or username == "seriousgoosie":
      badge = DH.get_badge("sparkly_testing")
    else:
      badge = DH.get_badge("testing")
    new_badge = DH.give_badge_to_user(user, badge)
    

