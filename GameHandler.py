from datetime import datetime
from data.DataHandler import DataHandler
from Scraper import Scraper
import random


DH = DataHandler()
Scraper = Scraper()


def hasPrompt(user, prompt):
  user_prompts = DH.where_select("*", "user_prompts", f"user_id = '{user.id}' AND prompt_id = '{prompt.id}'")
  return(len(user_prompts)>0)


def check_nb_special(nb):
  point = str(nb)
  if "69" in point:
    return True
  if "42" in point:
    return True
  if point[-1] == "6":
    return True
  return False


class GameHandler:
  def __init__(self):
    genres_data = DH.where_select("*", "genre", "1=1 order by display_order")
    self.genres = genres_data
    self.genre_react_emojis = {}
    for genre in genres_data:
      self.genre_react_emojis[genre["name"]] = genre["emoji"]

  ## Funsies
  def getRandomHelloGif(self):
    gifs = DH.basic_select("*", "hello_gif")
    return random.choice(gifs)

  def addHello(self, member):
    DH.basic_update("user", f"nb_hellos = nb_hellos + 1", f"name = '{member.name}'")
    return
  
  def addThanks(self, member):
    DH.basic_update("user", f"nb_thanks = nb_thanks + 1", f"name = '{member.name}'")
    return
    

  ## Board action
  def saveBingo(self, member, genrename):
    user = DH.get_user(member.name)
    badge = DH.get_badge("bingo_" + genrename)
    other_badge = DH.get_badge("fullcard_" + genrename)
    where_clause = f"user_id = '{user.id}' AND (badge_id = '{badge.id}' OR badge_id = '{other_badge.id}')"
    user_badge = DH.where_select("*", "user_badges", where_clause)
    if len(user_badge) == 0:
      DH.basic_insert("user_badges", "(user_id, badge_id)", f"({user.id}, {badge.id})")
      return badge
    else:
      return
  
  def cancelBingo(self, member, genrename):
    user = DH.get_user(member.name)
    badge = DH.get_badge("bingo_" + genrename)
    where_clause = f"user_id = '{user.id}' AND badge_id = '{badge.id}'"
    user_badge = DH.where_select("*", "user_badges", where_clause)
    if len(user_badge) > 0:
      DH.basic_delete("user_badges", where_clause)
      return badge
    else:
      return

  def validatePrompt(self, username, genrename, prompt_spot):
    user = DH.get_user(username)
    genre = DH.get_genre(genrename)
    prompt = DH.get_prompt(genre, prompt_spot)
    prompts = DH.where_select("*", "user_prompts", f"user_id = {user.id} and prompt_id = {prompt.id}")
    if len(prompts) == 0:
      DH.basic_insert("user_prompts", "(user_id, prompt_id)", f"('{user.id}', '{prompt.id}')")
      return prompt.description
    return

  def cancelPrompt(self, username, genrename, prompt_spot):
    user = DH.get_user(username)
    genre = DH.get_genre(genrename)
    prompt = DH.get_prompt(genre, prompt_spot)
    where_clause = f"user_id = '{user.id}' AND prompt_id = '{prompt.id}'"
    prompts = DH.where_select("*", "user_prompts", where_clause)
    if len(prompts) > 0:
      DH.basic_delete("user_prompts", where_clause)
      return prompt.description
    return


  ## Infos
  def getCardInfo(self, username, genrename):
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
      if hasPrompt(user, prompt):
        image_line_file_name[line] += "1"
      else:
        image_line_file_name[line] += "0"
    return image_line_file_name

  def getMemberBadges(self, username):
    user = DH.get_user(username)
    badges = DH.get_user_badges(user)
    badge_res = {}
    active_planktonn_badges = []
    for badge in badges:
      if badge.is_active:
        if "bingo" in badge.name or "fullcard" in badge.name:
          year = badge.year
          if year not in badge_res:
            badge_res[year] = {
              "bingo_badges" : [],
              "special_badges" : []
            }
          badge_res[year]["bingo_badges"].append(badge)
        else:
          if "planktonn" in badge.name:
            active_planktonn_badges.append(badge)
          else:
            year = badge.year
            if year not in badge_res:
              badge_res[year] = {
                "bingo_badges" : [],
                "special_badges" : []
              }
            badge_res[year]["special_badges"].append(badge)
    return (badge_res, active_planktonn_badges)

  def getMemberBooks(self, discord_user):
    user = DH.get_user(discord_user.name)
    books = DH.get_user_books(user)
    return books

  def getAllActiveBadges(self):
    return DH.get_active_badges()

  def getSuggestions(self, genrename=""):
    res = {}
    where_clause = "genre.name != 'main' order by genre.id, prompt.spot"
    if genrename != "":
      where_clause = f"genre.name = '{genrename}' order by prompt.spot"
    prompt_data = DH.where_select("prompt.description as description, prompt.related_lists as lists, genre.name as genre, genre.emoji as genre_emoji", "prompt join genre on genre.id = prompt.genre_id", where_clause)
    for item in prompt_data:
      if item["genre"] not in res:
        res[item["genre"]] = []
      if item["lists"] != None and item["lists"] != "":
        res[item["genre"]].append(item)
    return res

  def getHallOfFameGenre(self, genrename):
    full_badge = DH.get_badge("fullcard_" + genrename)
    bingo_badge = DH.get_badge('bingo_' + genrename)
    full_users = DH.where_select(f"user.name as name", "user join user_badges on user_badges.user_id = user.id", f"user_badges.badge_id = {full_badge.id}")
    bingo_users = DH.where_select(f"user.name as name", "user join user_badges on user_badges.user_id = user.id", f"user_badges.badge_id = {bingo_badge.id}")
    return (full_users, full_badge, bingo_users, bingo_badge)
  
  def getHallOfFame(self, genrename):
    if genrename != "":
      return {genrename : self.getHallOfFameGenre(genrename)}
    else:
      res = {}
      for genre in self.genres:
        res[genre['name']] = self.getHallOfFameGenre(genre['name'])
      return res
  
  ## Badges
  def giveParticipationBadge(self, username):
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
    success = DH.give_badge_to_user(user, badge)
    if success:
      return badge
    else:
      return

  def boughtGoosieCoffee(self, username):
    user = DH.get_user(username)
    badge = DH.get_badge("goosie_coffee")
    DH.give_badge_to_user(user, badge)
    return badge

  def userConsented(self, name):
    user = DH.get_user(name)
    return user.dm_consent

  def userGivesConsent(self, username):
    user = DH.get_user(username)
    DH.basic_update("user", "dm_consent = 1", f"id = {user.id}")
  
  def checkBooksReadBadge(self, username, nb_read):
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
        return(new_badge, number_threshold)
    return

  def checkEveryGenreBadge(self, username):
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

    main = [genre['id'] for genre in self.genres if genre['name'] == "main"]
    main_id = main[0]
    if main_id in genre_ids_from_prompts:
      genre_ids_from_prompts.remove(main_id)

    if len(genre_ids_from_prompts) > 9:
      DH.basic_insert("user_badges", "(user_id, badge_id)", f"({user.id}, {badge.id})")
      return f"Congratulations **{username}** ! You've won the {badge.discord_name} badge for ticking a box in at least 10 genre board !"
    return

  async def checkCardFull(self, ctx, username, genrename):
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
          case "covers":
            message = f"Congrats **{ctx.author.mention}** on ticking everything on the {badge.discord_name} {genrename} board 🎉! I think you've covered everything !"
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

  ## Temporary
  def givePointsBadge(self):
    badge = DH.get_badge("read_special_points")
    users = DH.basic_select("*", "user")
    for user in users:
      points = DH.where_select("*", "points", f"user_id = {user['id']}")
      for point in points:
        if check_nb_special(point["nb_point"]):
          user = DH.get_user(user['name'])
          DH.give_badge_to_user(user, badge)
          break
 
    
  async def checkCurrentReadsBadge(self, username, pb_name=''):
    user = DH.get_user(username)
    if user.pb_name == "" and pb_name == "":
      return
    else:
      if pb_name != "":
        DH.basic_update("user", f"pb_name = '{pb_name}'", f"id = {user.id}")   
      else :
        pb_name = user.pb_name
      reads = await Scraper.get_user_current_reads(user.pb_name)
      if len(reads) > 3:
        badge = DH.get_badge("read_more_3_same_time")
        DH.give_badge_to_user(user, badge)
      return
  
  async def checkNbBooksRead(self, username, pb_name=''):
    user = DH.get_user(username)
    if user.pb_name == "" and pb_name == "":
      return
    else:
      if pb_name != "":
        DH.basic_update("user", f"pb_name = '{pb_name}'", f"id = {user.id}")   
      if user.pb_id == "":
        pb_id = await Scraper.get_user_pb_id(self, pb_name)
      else:
        pb_id = user.pb_id
      nb_reads = await Scraper.get_user_number_finished_reads(pb_id)
      r = nb_reads%10;
      if r == 0:
        badge = DH.get_badge("read_dizaine_of_books")
        DH.give_badge_to_user(user, badge)
      return
      
  async def checkHeartBadges(self, username, pb_name=''):
    user = DH.get_user(username)
    if user.pb_name == "" and pb_name == "":
      return
    else:
      if pb_name != "":
        DH.basic_update("user", f"pb_name = '{pb_name}'", f"id = {user.id}")
      else:
        pb_name = user.pb_name
      badge = DH.get_badge("has_heart_pb_badge")
      already_has_bagde = DH.where_select("*", "user_badges", f"user_id = {user.id} and badge_id = {badge.id}")
      if len(already_has_bagde) > 0:
        return
      list_badges = await Scraper.get_user_pb_badges(pb_name)
      okay_badge_ids = [
        "50a7f96a-72c3-4846-a31c-47b7a2bf906c",
        "ffa07c2f-3cc7-4745-9404-b69172475ea1",
        "5783cfac-a3bb-493f-8701-cb33360c5f95"
        "ec060abb-f4bf-4699-9522-df3356dc34ff",
        "67eed122-fcfa-4cc8-96fb-84104f8a05cf",
        "aa00fa1b-1e29-4615-ad2d-4622eaceb91f",
        "6c17fc60-4a24-45a2-a45e-f32e1dee7793",
        "1d6d61a4-d867-436b-b4fd-abf515b2fdc5",
        "682adb60-5216-436d-9414-bb7d17e212fb",
        "68fa3863-3dd8-40b3-807b-852faa9b8e6b",
        "832a5c59-0c9c-412b-a48b-b5bc93f713c8",
        "80c93f44-887b-43a2-a67b-8d73e2289611",
        "e4577f7b-5446-4dd0-8b39-c0e60a84a680",
        "b2af5e3d-e3a7-405f-8da8-73bf937d18aa",
        "b7805168-f34a-4694-9a9e-c8bb6c23e557"
      ]
      for pb_badge in list_badges:
        if pb_badge['quest_uuid'] in okay_badge_ids:
          DH.give_badge_to_user(user, badge)
          break
      return

  def checkReadTitleMoreFive(self):
    user_ids = DH.where_select('id', 'user', "pb_name != ''")
    for item in user_ids:
      user_id = item['id']
      user_books = DH.where_select('book.id as id, book.title as title', 'book join user_books on book.id = user_books.book_id', f" user_books.user_id = {user_id}")
      for book in user_books:
        title = book["title"]
        title_without_parenthesis = title.split('(')
        title_words = title_without_parenthesis[0].split(' ')
        if '' in title_words:
          title_words.remove('')
        if len(title_words) > 5:
          user = DH.get_user_from_id(user_id)
          badge = DH.get_badge("read_more_5_word_title")
          DH.give_badge_to_user(user, badge)
          break
      
  ## Scraper involved
  async def updatePbListsContent(self):
    lists = DH.basic_select("*", "pb_list")
    for list_item in lists:
      list_books = await Scraper.get_books_of_pb_list(list_item["uuid"])
      known_books = DH.where_select("book_uuid", "pb_list_books", f"list_id = {list_item['id']}")
      for book in list_books:
        book_item = {"book_uuid": book["uuid"]}
        if book_item not in known_books:
          data = f"('{list_item['id']}','{book['uuid']}')"
          DH.basic_insert("pb_list_books", "(list_id, book_uuid)", data)

  async def importGoosieFaves(self):
    shelf = await Scraper.get_books_of_pb_shelf("1682df64-b675-40c9-a6bd-e418202defb7")
    known_books = DH.basic_select("uuid", "valouz_faves")
    for book in shelf:
      book_item = {"book_uuid": book["book_uuid"]}
      if book_item not in known_books:
        data = f"('{book['book_uuid']}')"
        DH.basic_insert("valouz_faves", "(uuid)", data)

  async def giveJulyBadge(self):
    badge = DH.get_badge('read_from_goosie_faves')
    users = DH.basic_select('*', 'user')
    faves = DH.basic_select('*', "goosie_faves")
    for user in users:
      user_books = DH.where_select("uuid", "book join user_books on user_books.book_id = book.id", f"user_books.user_id = {user["id"]}")
      has_book = False
      for user_book in user_books:
        for valouz_book in faves:
          if user_book['uuid'] == valouz_book['uuid']:
            object_user = DH.get_user(user['name'])
            DH.give_badge_to_user(object_user, badge)
            has_book = True
            break
        if has_book:
          break
  

  async def getMyLists(self, username, pb_name=''):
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
      lists = await Scraper.get_lists_of_user(pb_id)
      filename = await Scraper.get_pdf_of_lists_of_user(pb_id, lists)
      return filename
    
  async def getMyPosts(self, username, pb_name=''):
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
      filename = await Scraper.get_posts_of_user(pb_id)
      return filename

  async def importBooks(self, username, pb_name=''):
    user = DH.get_user(username)
    if user.pb_name == "" and pb_name == "":
      return "invalid"
    else:
      if pb_name != "":
        books = await Scraper.get_books_of_user_and_save_them(pb_name)

        DH.basic_update("user", f"pb_name = '{pb_name}'", f"id = {user.id}")        
      else:
        pb_name = user.pb_name
        books = await Scraper.get_books_of_user_and_save_them(pb_name)
      if len(books) == 0:
        return
      already_stored_data = DH.get_user_books(user)
      for book in already_stored_data:
        if book not in books:
          where_clause = f"user_id = '{user.id}' AND book_id = '{book.id}'"
          DH.basic_delete("user_books", where_clause)
      for book in books:
        if book not in already_stored_data:
          DH.user_read_book(user.id, book.id)
    return(books)

  async def getLibrary(self, username, pb_name='', file_type='pdf'):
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
      if file_type == 'pdf':
        filename = await Scraper.get_pdf_of_books(pb_id, books)
      # elif file_type == 'csv':
      #   filename = await Scraper.get_csv_of_books(pb_id, books)
      return filename
    
  # async def saveUserPoints(self, username, pb_name=''):
  #   user = DH.get_user(username)
  #   if user.pb_name == "" and pb_name == "":
  #     return
  #   else:
  #     if pb_name != "":
  #       DH.basic_update("user", f"pb_name = '{pb_name}'", f"id = {user.id}")   
  #     else :
  #       pb_name = user.pb_name
  #     nb_points = await Scraper.get_user_points(pb_name)
  #     date = datetime.now()
  #     DH.basic_insert('points', "(user_id, nb_point, created_at)", f"('{user.id}', '{nb_points}', '{date}')")
  #     return

  async def checkListBadges(self, username):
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
