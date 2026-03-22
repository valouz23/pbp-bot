from data.DataHandler import DataHandler
from Scraper import Scraper
import json

DH = DataHandler()
S = Scraper()

def remove_useless_books():
  user_books = DH.basic_select("book_id", 'user_books')
  books = DH.basic_select("id", "book")
  for item in books:
    book_id = item["id"]
    if {"book_id": book_id} not in user_books:
      DH.basic_delete("book", f"id = {book_id}")
      print(book_id)

def save_current_data():
  db = DH.create_connection()
  cursor = db.cursor()
  user_query = f"SELECT * FROM user;"
  cursor.execute(user_query)
  users = cursor.fetchall()
  json_data = {}
  
  for data in users:
    temp = {
      "pb_name" : data['pb_name'],
      "pb_id" : data['pb_id'],
      "dm_consent" : data['dm_consent'],
      "badges" : [],
      "prompts" : []
    }
    badges_query = f"SELECT * FROM user_badges join badge on badge.id = user_badges.badge_id;"
    cursor.execute(badges_query)
    badges = cursor.fetchall()
    for badge in badges:
      temp["badges"].append(badge["name"])
    prompts_query = f"SELECT * FROM user_prompts join prompt on prompt.id = user_prompts.prompt_id;"
    cursor.execute(prompts_query)
    prompts = cursor.fetchall()
    for prompt in prompts:
      temp["prompts"].append(prompt["description"])
    json_data[data['name']] = temp
  db.close()
  json_str = json.dumps(json_data)

  with open("./data_copy.json", "w") as f:
    f.write(json_str)
  print("done")

# save_current_data()
# remove_useless_books()
