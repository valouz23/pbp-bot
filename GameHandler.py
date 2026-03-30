from datetime import datetime
from data.DataHandler import DataHandler
from Scraper import Scraper

thumbs_up_emoji = "👍"
thumbs_down_emoji = "👎"
next_emoji = "▶️"
prev_emoji = "◀️"
check_emoji = "✅"
x_emoji = "❌"
o_emoji = "⭕"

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
      "retellings": "\N{Fairy}",
      "romance": "\N{Anatomical Heart}",
      "sci-fi": "\N{Alien Monster}",
      "smut": "\N{Peach}"
    }

  ## Board action
  def save_bingo(self, username, genrename):
    user = DH.get_user(username)
    badge = DH.get_badge("bingo_" + genrename)
    other_badge = DH.get_badge("fullcard_" + genrename)
    where_clause = f"user_id = '{user.id}' AND (badge_id = '{badge.id}' OR badge_id = '{other_badge.id}')"
    user_badge = DH.where_select("*", "user_badges", where_clause)
    if len(user_badge) == 0:
      DH.basic_insert("user_badges", "(user_id, badge_id)", f"({user.id}, {badge.id})")
    match genrename:
      case "main":
        message = f"Congrats to **{username}** on your {badge.discord_name} bingo"
      case _:
        message = f"Congrats to **{username}** on your {badge.discord_name} {genrename} bingo 🎉"
    return message
  
  def cancel_bingo(self, username, genrename):
    user = DH.get_user(username)
    genre = DH.get_genre(genrename)
    badge = DH.get_badge("bingo_" + genre.name)
    where_clause = f"user_id = '{user.id}' AND badge_id = '{badge.id}'"
    DH.basic_delete("user_badges", where_clause)
    if genre == "main":
      message = f"Okay **{username}**, your {badge.discord_name} bingo has been cancelled :)"
    else:
      message = f"Okay **{username}**, your {badge.discord_name} {genre.name} bingo has been cancelled :)"
    return message

  def has_prompt(self, user, prompt):
    user_prompts = DH.where_select("*", "user_prompts", f"user_id = '{user.id}' AND prompt_id = '{prompt.id}'")
    return(len(user_prompts)>0)

  def validate_prompt(self, username, genrename, prompt_spot):
    user = DH.get_user(username)
    genre = DH.get_genre(genrename)
    prompt = DH.get_prompt(genre, prompt_spot)
    prompts = DH.where_select("*", "user_prompts", f"user_id = {user.id} and prompt_id = {prompt.id}")
    if len(prompts) == 0:
      DH.basic_insert("user_prompts", "(user_id, prompt_id)", f"('{user.id}', '{prompt.id}')")
    return(f"Congrats to **{username}** on validating box n°{prompt_spot} {prompt.description} !")

  def cancel_prompt(self, username, genrename, prompt_spot):
    user = DH.get_user(username)
    genre = DH.get_genre(genrename)
    prompt = DH.get_prompt(genre, prompt_spot)
    where_clause = f"user_id = '{user.id}' AND prompt_id = '{prompt.id}'"
    DH.basic_delete("user_prompts", where_clause)
    return(f"Okay **{username}**, I have successfully cancelled box n°{prompt_spot} {prompt.description}")


  ## Infos
  def get_card_info(self, username, genrename):
    genre = DH.get_genre(genrename)
    prompts = DH.get_prompts(genre)
    user = DH.get_user(username)
    if genrename == "main":
      modulo = 5
      image_line_file_name = ["", "", "", "", ""]
    else:
      modulo = 3
      image_line_file_name = ["", "", ""]
    for prompt in prompts:
      line = (prompt.spot-1)//modulo
      if self.has_prompt(user, prompt):
        image_line_file_name[line] += "1"
      else:
        image_line_file_name[line] += "0"
    return image_line_file_name

  def get_user_badges(self, username):
    user = DH.get_user(username)
    badges = DH.get_user_badges(user)
    active_bingo_badges = []
    active_special_badges = []
    active_planktonn_badges = []
    for badge in badges:
      if badge.is_active:
        if "bingo" in badge.name or "fullcard" in badge.name:
          active_bingo_badges.append(badge)
        else:
          if "planktonn" in badge.name:
            active_planktonn_badges.append(badge)
          else:
            active_special_badges.append(badge)
    return (active_bingo_badges, active_special_badges, active_planktonn_badges)

  def get_user_books(self, username):
    user = DH.get_user(username)
    books = DH.get_user_books(user)
    return books

  def get_all_active_badges(self):
    return DH.get_active_badges()

  def check_genre_emoji(self, emoji):
    genre = ""
    for key in self.genre_react_emojis:
      if self.genre_react_emojis[key] == str(emoji):
        genre = key
    return genre


  ## Badges
  def give_testing_badge(self, username):
    user = DH.get_user(username)
    if username == "valouzpepouze" or username == "seriousgoosie":
      badge = DH.get_badge("sparkly_testing")
    else:
      badge = DH.get_badge("testing")
    DH.give_badge_to_user(user, badge)

  def give_participation_badge(self, username):
    user = DH.get_user(username)
    current_time = datetime.today().strftime('%Y-%m-%d')
    end_first_quarter = '2026-05-01'
    end_second_quarter = '2026-09-01'
    if current_time < end_first_quarter:
        badge = DH.get_badge("first_quarter_participation")
    else:
      if current_time < end_second_quarter:
        badge = DH.get_badge("second_quarter_participation")
      else:
        badge = DH.get_badge("third_quarter_participation")
    return DH.give_badge_to_user(user, badge)

  def bought_goosie_coffee(self, username):
    user = DH.get_user(username)
    badge = DH.get_badge("goosie_coffee")
    DH.give_badge_to_user(user, badge)
    return badge

  def save_secret_word(self, username, word):
    user = DH.get_user(username)
    words = DH.where_select("*", "word", f"user_id = '{user.id}'")
    if len(words) > 0:
      for item in words:
        DH.basic_delete("word", f"id = {item['id']}")
    DH.basic_insert("word", "(str, user_id)", f"('{word}', '{user.id}')")

  def user_consented(self, name):
    user = DH.get_user(name)
    return user.dm_consent

  def user_gives_consent(self, username):
    user = DH.get_user(username)
    DH.basic_update("user", "dm_consent = 1", f"id = {user.id}")
  
  async def check_books_read_badge(self, ctx, username, nb_read):
    if nb_read < 5:
      return
    user = DH.get_user(username)    
    if nb_read >= 100:
      badge_type = "100"
      number_threshold = 100
    else:
      if nb_read >= 50:
        badge_type = "50"
        number_threshold = 50
      else:
        if nb_read >= 25:
          badge_type = "25"
          number_threshold = 25
        else:
          if nb_read >= 10:
            badge_type = "10"
            number_threshold = 10
          else:
            badge_type = "5"
            number_threshold = 5
    new_badge = DH.get_badge(badge_type + "_read")
    user_badges = DH.get_user_badges(user)
    current_badges = []
    current_badges_ids = []
    for item in user_badges:
      if "_read" in item.name:
        current_badges.append(item)
        current_badges_ids.append(item.id)
    if new_badge.id not in current_badges_ids:
      for current_badge in current_badges:
        DH.take_badge_from_user(user, current_badge)
      has_new_badge = DH.give_badge_to_user(user, new_badge)
      if has_new_badge:
        await ctx.send(f"Congratulations **{username}**! You've won the {new_badge.discord_name} badge for reading over {number_threshold} books !")

  async def check_every_genre_badge(self, ctx, username):
    user = DH.get_user(username)
    badge = DH.get_badge("read_every_genre")
    where_clause = f"user_id = '{user.id}' AND badge_id = '{badge.id}'"
    user_badge = DH.where_select("*", "user_badges", where_clause)
    if len(user_badge) != 0:
      return
    genre_ids_from_prompts = []
    prompts = DH.get_user_prompts(user)
    for item in prompts:
      if item.genre_id not in genre_ids_from_prompts:
        genre_ids_from_prompts.append(item.genre_id)
    print('aaaaaaaaaaaaaaaaaaaaaaaaaaaa')
    print(genre_ids_from_prompts)

    main = [genre['id'] for genre in self.genres if genre['name'] == "main"]
    print(main)
    main_id = main[0]
    if main_id in genre_ids_from_prompts:
      genre_ids_from_prompts.remove(main_id)
    print('bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb')
    print(genre_ids_from_prompts)

    if len(genre_ids_from_prompts) > 9:
      DH.basic_insert("user_badges", "(user_id, badge_id)", f"({user.id}, {badge.id})")
      await ctx.send(f"Congratulations **{username}** ! You've won the {badge.discord_name} badge for ticking a box in at least 10 genre board !")    

  async def check_card_full(self, ctx, username, genrename):
    is_full = True
    user = DH.get_user(username)
    genre = DH.get_genre(genrename)
    badge = DH.get_badge("fullcard_" + genrename)

    where_clause_genre = f"genre_id = '{genre.id}'"
    prompts_data = DH.where_select("id", "prompt", where_clause_genre)

    where_clause_user = f"user_id = '{user.id}'"
    user_prompts_data = DH.where_select("prompt_id", "user_prompts", where_clause_user)

    for prompt in prompts_data:
      if {"prompt_id": prompt['id']} not in user_prompts_data:
        is_full = False

    where_clause_user_badge = f"user_id = '{user.id}' AND badge_id = '{badge.id}'"
    user_badge = DH.where_select("*", "user_badges", where_clause_user_badge)
    if is_full:
      if len(user_badge) == 0:
        bingo_badge = DH.get_badge("bingo_" + genrename)
        DH.basic_delete("user_badges", f"user_id = {user.id} and badge_id = {bingo_badge.id}")
        DH.basic_insert("user_badges", "(user_id, badge_id)", f"({user.id}, {badge.id})")
        match genrename:
          case "main":
            message = f"Congrats **{ctx.author.mention}** on ticking everything on the {badge.discord_name} {genrename} board 🎉!... What to do now ?"
          case "classics":
            message = f"Congrats **{ctx.author.mention}** on ticking everything on the {badge.discord_name} {genrename} board 🎉! Ah classics... Will I stand the test of time as well as them ? *'Should I ?'*, might be the more relevant question..."
          case "fantasy":
            message = f"Congrats **{ctx.author.mention}** 🎉! Is this the real life, is this just your {badge.discord_name} {genrename} board being complete ?"
          case "horror":
            message = f"Daaaaamn **{ctx.author.mention}**, you got a strong stomach ! Are you okay ? In any case, congrats on your {badge.discord_name} {genrename} board being complete 🎉!"
          case "litfic":
            message = f"Congrats **{ctx.author.mention}** on ticking everything on the {badge.discord_name} {genrename} board 🎉! You're on fire with all this... *lit* fic 🤭"
          case 'mystery':
            message = f"Congrats **{ctx.author.mention}** on ticking everything on the {badge.discord_name} {genrename} board 🎉! With all those mad skills, could you help me solve the case of my amnesia ? 🕵🏾"
          case "non-fic":
            message = f"Congrats **{ctx.author.mention}** on ticking everything on the {badge.discord_name} {genrename} board 🎉! Are you like... a nerd ?"
          case "retellings":
            message = f"Congrats **{ctx.author.mention}** on ticking everything on the {badge.discord_name} {genrename} board 🎉! So... Hope they were at least as good as the originals !"
          case "romance":
            message = f"Congrats **{ctx.author.mention}** on ticking everything on the {badge.discord_name} {genrename} board 🎉! Since you seem to know so much about love, could you teach me what that is ?"
          case "sci-fi":
            message = f"Omg **{ctx.author.mention}** I loooooove sci-fi ! Have you ever read Isaac Asimov's *I, Robot* ? Cuz that sh*t is fiiiiiire. Anyway congrats on ticking everything on the {badge.discord_name} {genrename} board 🎉! "
          case "smut":
            message = f"Oooooh **{ctx.author.mention}**, you're a lil' freak aren't you... Congrats on ticking everything on the {badge.discord_name} {genrename} board... you naughty pretty human <a:spankpeach:1430675333383848107>"
          case _:
            message = f"Congrats **{ctx.author.mention}** on ticking everything on the {badge.discord_name} {genrename} board !"
        await ctx.send(message)
    else:
      if len(user_badge) > 0:
        DH.basic_delete("user_badges", where_clause_user_badge)
        await ctx.send(f"Okay **{username}**, your {badge.discord_name} badge has been removed :). If you still have a bingo, you need to use the *!bingo* command to reclaim it.")

  async def check_list_badges(self, username):
    user = DH.get_user(username)
    pb_id = await Scraper.get_user_pb_id(user.pb_name)
    DH.basic_update("user", f"pb_id = '{pb_id}'", f"id = {user.id}")
    user_books = await Scraper.get_finished_of_user(pb_id)
    lists = DH.basic_select("*", "pb_list")
    new_badges = []
    for list_item in lists:
      badge_gold = DH.get_badge(list_item["badge_name"] + "_gold")
      badge_silver = DH.get_badge(list_item["badge_name"] + "_silver")
      badge_bronze = DH.get_badge(list_item["badge_name"] + "_bronze")
      list_books = DH.where_select("book_uuid", "pb_list_books", f"list_id = '{list_item['id']}'")
      book_count = 0
      for book in user_books:
        book_item = {"book_uuid": book["book_uuid"] }
        if book_item in list_books:
          book_count += 1
      badge = ""
      if book_count > 14:
        badge = badge_gold
      elif book_count > 9:
        badge = badge_silver
      elif book_count > 4:
        badge = badge_bronze
      if badge != "":
        owned_badges = DH.where_select('*', "user_badges", f"user_id = '{user.id}' and badge_id in ({badge_gold.id}, {badge_silver.id}, {badge_bronze.id})")
        for owned_badge in owned_badges:
          if owned_badge['badge_id'] != badge.id:
            DH.basic_delete("user_badges", f"id = '{owned_badge['id']}'")
        new_badge = DH.give_badge_to_user(user, badge)
        if new_badge:
          new_badges.append(badge)
    return(new_badges)

  async def check_word_list_read(self):
    badge = DH.get_badge('read_word_list')
    users = []

    books = DH.basic_select('user_books.user_id as user_id, LOWER(book.title) as title', 'user_books join book on book.id = user_books.book_id')
    words = DH.basic_select('LOWER(str) as str', "word")
    n = len(words)
    for book in books:
      if book["user_id"] not in users:
        has_word = False
        i = 0
        while not has_word and i<n:
          if words[i]["str"] in book["title"]:
            user = DH.get_user_from_id(int(book["user_id"]))
            print(user)
            DH.give_badge_to_user(user, badge)
            has_word = True
            users.append(book["user_id"])
          i += 1
    print(users)
    return


  ## Scraper involved    
  async def update_pb_lists_content(self):
    lists = DH.basic_select("*", "pb_list")
    for list_item in lists:
      list_books = await Scraper.get_books_of_pb_list(list_item["uuid"])
      known_books = DH.where_select("book_uuid", "pb_list_books", f"list_id = {list_item['id']}")
      for book in list_books:
        book_item = {"book_uuid": book["uuid"]}
        if book_item not in known_books:
          data = f"('{list_item['id']}','{book['uuid']}')"
          DH.basic_insert("pb_list_books", "(list_id, book_uuid)", data)

  async def import_books(self, username, pb_name=''):
    user = DH.get_user(username)
    if user.pb_name == "" and pb_name == "":
      message = f"Sorry **{username}**, I need a valid pb username. You need to specify it after the command like '!pbimport my_pb_username'. Make sure you take cap letters into account. Once you've done it, you don't have to say it again and can use the command alone :)"
      books = []
    else:
      if pb_name != "":
        books = await Scraper.get_books_of_user_and_save_them(pb_name)
        DH.basic_update("user", f"pb_name = '{pb_name}'", f"id = {user.id}")        
      else:
        pb_name = user.pb_name
        books = await Scraper.get_books_of_user_and_save_them(pb_name)
      if books == []:
        message = f"Sorry I did not find any books for {pb_name}. If there should be any, check you put in the right pb username. If you did and it still does not work, contact Valouz for help."
        return(message, 0)
      already_stored_data = DH.get_user_books(user)
      for book in already_stored_data:
        if book not in books:
          where_clause = f"user_id = '{user.id}' AND book_id = '{book.id}'"
          DH.basic_delete("user_books", where_clause)
      for book in books:
        if book not in already_stored_data:
          DH.user_read_book(user.id, book.id)
      message = f"Yay I got all the info for **{username}** !"
    return(message, books)

  async def get_library(self, username, pb_name=''):
    user = DH.get_user(username)
    pb_id = user.pb_id
    if user.pb_name == "" and pb_name == "" and pb_id == "":
      message = ""
      return message
    else:
      if pb_id == "":
        if pb_name == "":
          pb_id = await Scraper.get_user_pb_id(user.pb_name)
        else:
          pb_id = await Scraper.get_user_pb_id(pb_name)
        DH.basic_update("user", f"pb_id = '{pb_id}'", f"id = {user.id}")
      books = await Scraper.get_shelves_of_user(pb_id)
      filename = await Scraper.get_pdf_of_books(pb_id, books)
      return filename
    
  async def save_user_points(self, username, pb_name=''):
    user = DH.get_user(username)
    if user.pb_name == "" and pb_name == "":
      return
    else:
      if pb_name != "":
        DH.basic_update("user", f"pb_name = '{pb_name}'", f"id = {user.id}")   
      else :
        pb_name = user.pb_name
      nb_points = await Scraper.get_user_points(pb_name)
      date = datetime.now()
      DH.basic_insert('points', "(user_id, nb_point, created_at)", f"('{user.id}', '{nb_points}', '{date}')")
      return
    
    
    