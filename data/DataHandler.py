import pymysql.cursors
from data.models.user import User
from data.models.badge import Badge
from data.models.genre import Genre
from data.models.prompt import Prompt
from data.models.book import Book
from env import get_host
from env import get_password
from env import get_user
from env import get_dbname

host = get_host()
user = get_user()
password = get_password()
db_name = get_dbname()

class DataHandler:
  def __init__(self):
    self.genre_list = ["classics", "fantasy", "horror", "litfic", "mystery", "non-fic", "retellings", "romance", "sci-fi", "smut"]

  def create_connection(self):
    connection = pymysql.connect(
      host=host,
      user=user,
      password=password,
      database=db_name,
      cursorclass=pymysql.cursors.DictCursor
    )
    return connection

  def create_db(self):
    db = self.create_connection()
    cursor = db.cursor()
    cursor.execute("CREATE DATABASE bingo")
    return cursor
  
  def create_table(self, name, columns=[("name", "VARCHAR(255)")]):
    db = self.create_connection()
    cursor = db.cursor()
    table_query = f"""CREATE TABLE {name} ("""
    for item in columns:
      table_query += f"""{item[0]} {item[1]}, """
    table_query = table_query[:-2]
    table_query += """);"""
    cursor.execute(table_query)
    db.commit()
    db.close()

  def basic_select(self, properties, table):
    db = self.create_connection()
    cursor = db.cursor()
    query = f"SELECT {properties} FROM {table};"
    cursor.execute(query)
    result = cursor.fetchall()
    db.close()
    return result

  def where_select(self, properties, table, where_clause):
    db = self.create_connection()
    cursor = db.cursor()
    query = f"SELECT {properties} FROM {table} WHERE {where_clause};"
    cursor.execute(query)
    result = cursor.fetchall()
    db.close()
    return result

  def basic_insert(self, table, fields, values):
    db = self.create_connection()
    cursor = db.cursor()
    query = f"INSERT INTO {table} {fields} VALUES {values};"
    cursor.execute(query)
    db.commit()
    db.close()

  def basic_delete(self, table, where_clause):
    db = self.create_connection()
    cursor = db.cursor()
    query = f"DELETE FROM {table} WHERE {where_clause};"
    cursor.execute(query)
    db.commit()
    db.close()

  def basic_update(self, table, new_data, where_clause):
    db = self.create_connection()
    cursor = db.cursor()
    query = f"UPDATE {table} SET {new_data} WHERE {where_clause};"
    cursor.execute(query)
    db.commit()
    db.close()


  def get_user(self, name, pb_name='', pb_id=''):
    users = self.where_select("*", "user", f"name = '{name}'")
    if len(users) == 0:
      self.basic_insert("user", "(name, pb_name, pb_id, dm_consent)", f"('{name}', '{pb_name}', '{pb_id}', 0)")
      users = self.where_select("*", "user", f"name = '{name}'")
    user_data = users[0]
    user = User(user_data["id"], user_data["name"], user_data["pb_name"], user_data["pb_id"], user_data["dm_consent"], user_data['nb_hellos'], user_data['nb_thanks'])
    return user
  
  def get_user_from_id(self, user_id):
    users = self.where_select("*", "user", f"id = '{user_id}'")
    if len(users) == 0:
      return User(0,",",0,0,0)
    user_data = users[0]
    user = User(user_data["id"], user_data["name"], user_data["pb_name"], user_data["pb_id"], user_data["dm_consent"], user_data['nb_hellos'], user_data['nb_thanks'])
    return user

  def get_user_prompts(self, user):
    where_clause = f"user_id = '{user.id}'"
    user_prompts_data = self.where_select("*", "user_prompts", where_clause)
    prompts = []
    for item in user_prompts_data:
      prompt_id = item['prompt_id']
      prompt_data = self.where_select("*", "prompt", f"id = '{prompt_id}'")
      prompt_data = prompt_data[0]
      prompt = Prompt(prompt_data["id"], prompt_data["description"], prompt_data["spot"], prompt_data["genre_id"])
      prompts.append(prompt)
    return prompts

  def get_user_books(self, user):
    where_clause = f"user_id = '{user.id}'"
    books_data = self.where_select("*", "user_books", where_clause)
    books = []
    for item in books_data:
      book_id = item["book_id"]
      where_clause = f"id = '{book_id}'"
      book_data = self.where_select("*", "book", where_clause)
      book_data = book_data[0]
      book = Book(book_data["id"], book_data["title"], book_data["author"], book_data["published_year"], book_data["uuid"])
      books.append(book)
    return books

  def get_user_badges(self, user):
    where_clause = f"user_id = '{user.id}' order by badge.year desc, badge.display_order"
    user_badges_data = self.where_select("user_badges.badge_id as badge_id", "user_badges join badge on badge.id = user_badges.badge_id", where_clause)
    badges = []
    for item in user_badges_data:
      badge_id = item["badge_id"]
      where_clause = f"id = '{badge_id}'"
      badge_data = self.where_select("*", "badge", where_clause)
      if len(badge_data) != 0:
        badge_data = badge_data[0]
        badge = Badge(badge_data["id"], badge_data["name"], badge_data["discord_name"], badge_data["is_active"], badge_data["description"], badge_data["year"])
        badges.append(badge)
    return(badges)


  def get_genre(self, name):
    genres = self.where_select("*", "genre", f"name = '{name}'")
    if len(genres) == 0:
      self.basic_insert("genre", "(name)", f"('{name}')")
      genres = self.where_select("*", "genre", f"name = '{name}'")
    genre_data = genres[0]
    genre = Genre(genre_data["id"], genre_data["name"])
    return genre


  def get_prompts(self, genre):
    where_clause = f"genre_id = '{genre.id}'"
    prompts_data = self.where_select("*", "prompt", where_clause)
    prompts = []
    for item in prompts_data:
      prompt = Prompt(item["id"], item["description"], item["spot"], item["genre_id"])
      prompts.append(prompt)
    return prompts

  def get_prompt(self, genre, spot):
    where_clause = f"genre_id = '{genre.id}'"
    prompts_data = self.where_select("*", "prompt", where_clause)
    prompt = None
    for item in prompts_data:
      if item["spot"] == spot:
        prompt = Prompt(item["id"], item["description"], item["spot"], item["genre_id"])
    return prompt

  def user_read_book(self, user_id, book_id):
    where_clause = f"user_id = {user_id} AND book_id = {book_id}"
    has_read = self.where_select("*", "user_books", where_clause)
    if len(has_read) == 0:
      self.basic_insert("user_books", "(user_id, book_id)", f"('{user_id}','{book_id}')")


  def get_badge(self, name):
    badges = self.where_select("*", "badge", f"name = '{name}'")
    if len(badges) == 0:
      self.basic_insert("badge", "(name, discord_name)", f"('{name}', '')")
      badges = self.where_select("*", "badge", f"name = '{name}'")
    badge_data = badges[0]
    badge = Badge(badge_data["id"], badge_data["name"], badge_data["discord_name"], badge_data["is_active"], badge_data["description"], badge_data['year'])
    return badge

  def get_active_badges(self):
    badges_data = self.where_select("*", "badge", "is_active = 1 order by display_order")
    badges = []
    for badge_data in badges_data:
      badge = Badge(badge_data["id"], badge_data["name"], badge_data["discord_name"], badge_data["is_active"], badge_data["description"], badge_data['year'])
      badges.append(badge)
    return(badges)

  def give_badge_to_user(self, user, badge):
    where_clause = f"user_id = '{user.id}' AND badge_id = '{badge.id}'"
    user_badge = self.where_select("*", "user_badges", where_clause)
    if len(user_badge) == 0:
      self.basic_insert("user_badges", "(user_id, badge_id)", f"({user.id}, {badge.id})")
      return True
    return False

  def take_badge_from_user(self, user, badge):
    where_clause = f"user_id = '{user.id}' AND badge_id = '{badge.id}'"
    self.basic_delete("user_badges", where_clause)
    return badge

