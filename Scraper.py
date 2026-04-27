import requests
import re
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from data.DataHandler import DataHandler
from data.models.book import Book
import aiohttp

DH = DataHandler()

def split_review(text, max_chars=1000):
  text = re.sub(r'<br\s*>', '<br/>', text)
  words = text.split()
  chunks = []
  current = []

  for word in words:
      current.append(word)
      if len(" ".join(current)) >= max_chars:
          chunks.append(" ".join(current))
          current = []

  if current:
      chunks.append(" ".join(current))

  return chunks

async def get_book_info(book_uuid):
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

async def save_book(title, author, year, uuid):
  where_clause = f"author = '{author}' AND title = '{title}'"
  book_data = DH.where_select("*", "book", where_clause)
  if len(book_data)==0:
    DH.basic_insert("book", "(title, author, published_year, uuid)", f"('{title}','{author}', '{year}', '{uuid}')")
    where_clause = f"author = '{author}' AND title = '{title}'"
    book_data = DH.where_select("*", "book", where_clause)
  book_data = book_data[0]
  book = Book(book_data["id"], book_data["title"], book_data["author"], book_data["published_year"], uuid)
  return book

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
            book_info = await get_book_info(uuid)
            book = await save_book(book_info[0], book_info[1], book_info[2], uuid)
            books.append(book)
          res = []
          for item in books:
            if item not in res:
              res.append(item)
          return res
    return []

  async def get_user_pb_id(self, pb_name):
    res = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{pb_name}")
    content = res.json()
    return(content['id'])
  
  async def get_user_points(self, pb_name):
    res = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{pb_name}")
    content = res.json()
    return(content['points'])

  async def get_user_current_reads(self, pb_name):
    res = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{pb_name}")
    content = res.json()
    return(content['currently_reading'])

  async def get_finished_of_user(self, user_id):
    books = []
    books_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{user_id}/user_books?status=finished&page=1&sort_by=title&asc=true")
    books_json = books_data.json()
    user_books = books_json["user_books"]
    page_count = books_json["total_pages"]
    books += user_books
    if page_count > 1:
      for i in range(2, page_count + 1):
        books_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{user_id}/user_books?status=finished&page={i}&sort_by=title&asc=true")
        books_json = books_data.json()["user_books"]
        books += books_json
    return books

  async def get_shelves_of_user(self, user_id):
    statuses = ["tbr", "current", "finished", "dnf", "paused", "interested"]
    books = []
    for status in statuses:
      books_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{user_id}/user_books?status={status}&page=1&sort_by=title&asc=true")
      books_json = books_data.json()
      user_books = books_json["user_books"]
      page_count = books_json["total_pages"]
      books += user_books
      if page_count > 1:
        for i in range(2, page_count + 1):
          books_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{user_id}/user_books?status={status}&page={i}&sort_by=title&asc=true")
          books_json = books_data.json()["user_books"]
          books += books_json
    return books
    
  async def get_pdf_of_books(self, user_id, books):
    filename = f"pdfs/library_{user_id}.pdf"
    data = [["Title", "Author", "Status", "Read Date", "Grade", "Review", "Shelves"]]

    for book in books:
      base = [
        book["title"],
        book["author_name"],
        book["status"],
        book["dates_read"],
      ]

      grade = ""
      review_chunks = [""]

      if book.get("review"):
        grade = book["review"].get("overall_rating", "")
        review_text = book["review"].get("review", "")
        if review_text:
          review_chunks = split_review(review_text)

      shelves = ", ".join(shelf["name"] for shelf in book["shelves"])

      for i, chunk in enumerate(review_chunks):
        if i == 0:
          row = base + [grade, chunk, shelves]
        else:
          row = ["", "", "", "", "", chunk, ""]

        data.append(row)
    styles = getSampleStyleSheet()
    small_style = ParagraphStyle(
      "Small",
      parent=styles["Normal"],
      fontSize=8,     # 👈 smaller font
      leading=10      # 👈 line spacing (important!)
    )
    pdf = SimpleDocTemplate(filename, pagesize=A4)
    wrapped_data = []
    for row in data:
      wrapped_row = []
      for cell in row:
        wrapped_row.append(Paragraph(str(cell), small_style))
      wrapped_data.append(wrapped_row)
    table = Table(wrapped_data, colWidths=[80, 60, 60, 50, 35, 200, 50])
    table.setStyle(TableStyle([
      ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
      ("GRID", (0, 0), (-1, -1), 1, colors.black),
      ("ALIGN", (1, 1), (-1, -1), "CENTER"),
      ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
      ("VALIGN", (0, 0), (-1, -1), "TOP"),  # helps wrapped text look better
    ]))
    pdf.build([table])

    return filename

  async def get_books_of_pb_list(self, list_uuid):
    books = []
    list_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/lists/{list_uuid}/books?page=1&sort_by=added_at&asc=false")
    list_json = list_data.json()
    books = list_json["books"]
    page_count = list_json["total_pages"]
    if page_count > 1:
      for i in range(2, page_count + 1):
        books_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/lists/{list_uuid}/books?page={i}&sort_by=added_at&asc=false")
        books_json = books_data.json()["books"]
        books += books_json
    return books
