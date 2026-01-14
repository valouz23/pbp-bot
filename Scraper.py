import requests
from bs4 import BeautifulSoup
from data.DataHandler import DataHandler
import json
from data.models.book import Book
import aiohttp

DH = DataHandler()

class Scraper:
  async def get_books_of_user_and_save_them(self, username):
    books = []
    async with aiohttp.ClientSession() as session:
      async with session.get(f"https://prod-pagebound-api.onrender.com/api/v1/yearly_goal?username={username}&page=1") as res:
        if res.status == 200:
          data = await res.json()
          if data == {'error': 'User not found'}:
            return []
          read_instances = data['reading_instances']
          total_pages = data['total_pages']
          for i in range(2, total_pages +1):
            async with session.get(f"https://prod-pagebound-api.onrender.com/api/v1/yearly_goal?username={username}&page={i}") as res:
              data = await res.json()
              read_instances += data['reading_instances']
          for item in read_instances:
            uuid = item["book"]["uuid"]
            book_info = await self.get_book_info(uuid)
            book = await self.save_book(book_info[0], book_info[1], book_info[2])
            books.append(book)
          res = []
          for item in books:
            if item not in res:
              res.append(item)
          return res

  async def get_book_info(self, book_uuid):
    # print(f"getting book {book_uuid}")
    async with aiohttp.ClientSession() as session:
      async with session.get('https://prod-pagebound-api.onrender.com/api/v1/books/' + book_uuid) as res:
        if res.status == 200:
          data = await res.json()
          data = data["book"]
          title = data["title"].replace("'", "\\\'")
          author = data["author_name"].replace("'", "\\\'")
          year = data["pub_year"]
          return(title, author, year)

  async def save_book(self, title, author, year):
    # print(f"saving {title}")
    where_clause = f"author = '{author}' AND title = '{title}'"
    book_data = DH.where_select("*", "book", where_clause)
    if len(book_data)==0:
      DH.basic_insert("book", "(title, author, published_year)", f"('{title}','{author}', '{year}')")
      where_clause = f"author = '{author}' AND title = '{title}'"
      book_data = DH.where_select("*", "book", where_clause)
    book_data = book_data[0]
    book = Book(book_data["id"], book_data["title"], book_data["author"], book_data["published_year"])
    return book


def get_follows_of_user():
  res = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/Valouz/follows?is_followers=false&page=1")
  # print(res.content)
  # data = res.json()
  # if data == {'error': 'User not found'}:
  #   return []
  # read_instances = data['reading_instances']
  # total_pages = data['total_pages']
  # for i in range(2, total_pages +1):
  #   # Making a GET request
  #   res = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/current/follows?is_followers=false&page={i}")
  #   data = res.json()
  #   read_instances += data['follows']
  # for item in read_instances:
  #   print(item)

get_follows_of_user()