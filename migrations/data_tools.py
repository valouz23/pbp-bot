import pymysql.cursors
from env import get_host
from env import get_password
from env import get_user

host = get_host()
user = get_user()
password = get_password()
db_name = "bingo"


def create_connection():
  connection = pymysql.connect(
    host=host,
    user=user,
    password=password,
    database=db_name,
    cursorclass=pymysql.cursors.DictCursor
  )
  return connection

def create_table(name, columns=[("name", "VARCHAR(255)")]):
  db = create_connection()
  cursor = db.cursor()
  table_query = f"""CREATE TABLE IF NOT EXISTS {name} ("""
  for item in columns:
    table_query += f"""{item[0]} {item[1]}, """
  table_query = table_query[:-2]
  table_query += """);"""
  print(table_query)
  cursor.execute(table_query)
  db.commit()
  db.close()


def basic_insert(table, fields, values):
  db = create_connection()
  cursor = db.cursor()
  query = f"INSERT INTO {table} {fields} VALUES {values};"
  cursor.execute(query)
  db.commit()
  db.close()

def where_select(properties, table, where_clause):
  db = create_connection()
  cursor = db.cursor()
  query = f"SELECT {properties} FROM {table} WHERE {where_clause};"
  cursor.execute(query)
  result = cursor.fetchall()
  db.close()
  return result

def get_genre(name):
  genres = where_select("*", "genre", f"name = '{name}'")
  if len(genres) == 0:
    basic_insert("genre", "(name)", f"('{name}')")
    genres = where_select("*", "genre", f"name = '{name}'")
  genre_data = genres[0]
  print(genre_data['id'])
  return genre_data['id']