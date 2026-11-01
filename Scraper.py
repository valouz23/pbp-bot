import requests
import re
from reportlab.lib.pagesizes import A4, letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from data.DataHandler import DataHandler
from data.models.book import Book
import aiohttp

# import xlwt

DH = DataHandler()

pdfmetrics.registerFont(
  TTFont("HaniySenty", "fonts/HanyiSentyPagodaRegular.ttf")
)

def split_review(text, max_chars=500):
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
  where_clause = f"uuid = '{uuid}'"
  book_data = DH.where_select("*", "book", where_clause)
  if len(book_data)==0:
    DH.basic_insert("book", "(title, author, published_year, uuid)", f"('{title}','{author}', '{year}', '{uuid}')")
    where_clause = f"uuid = '{uuid}'"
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
            if book_info == None:
              book = await save_book('title_placeholder', 'author_placeholder', '0000', uuid)
            else:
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
  
  async def get_user_pb_badges(self, pb_name):
      res = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{pb_name}/badges")
      content = res.json()
      return(content)
  
  async def get_user_points(self, pb_name):
    res = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{pb_name}")
    content = res.json()
    return(content['points'])

  async def get_user_current_reads(self, pb_name):
    res = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{pb_name}")
    content = res.json()
    return(content['currently_reading'])

  async def get_user_number_finished_reads(self, user_id):
    books_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{user_id}/user_books?status=finished&page=1&sort_by=title&asc=true")
    books_json = books_data.json()
    return(books_json["total_count"])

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
    statuses = ["finished"]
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

      shelves_chunks = split_review(", ".join(shelf["name"] for shelf in book["shelves"]))

      for i, chunk in enumerate(review_chunks):
        if i == 0:
          if i < len(shelves_chunks):
            row = base + [grade, chunk, shelves_chunks[0]]
          else:
            row = base + [grade, chunk, ""]
        else:
          if i < len(shelves_chunks):
            row = ["", "", "", "", "", chunk, shelves_chunks[i]]
          else:
            row = ["", "", "", "", "", chunk, ""]
        data.append(row)
      if (len(review_chunks) < len(shelves_chunks)):
        for i in range (len(review_chunks), len(shelves_chunks)):
          row = ["", "", "", "", "", "", shelves_chunks[i]]
          data.append(row)

    styles = getSampleStyleSheet()
    small_style = ParagraphStyle(
      "Small",
      fontName="HaniySenty",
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
    table = Table(wrapped_data, colWidths=[50, 50, 40, 40, 35, 200, 80])
    table.setStyle(TableStyle([
      ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
      ("GRID", (0, 0), (-1, -1), 1, colors.black),
      ("ALIGN", (1, 1), (-1, -1), "CENTER"),
      ("VALIGN", (0, 0), (-1, -1), "TOP"),  # helps wrapped text look better
    ]))
    pdf.build([table])

    return filename

  async def get_books_of_pb_list(self, list_uuid):
    books = []
    book_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/lists/{list_uuid}/books?page=1&sort_by=added_at&asc=false")
    book_json = book_data.json()
    books = book_json["books"]
    page_count = book_json["total_pages"]
    if page_count > 1:
      for i in range(2, page_count + 1):
        books_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/lists/{list_uuid}/books?page={i}&sort_by=added_at&asc=false")
        books_json = books_data.json()["books"]
        books += books_json
    return books
  
  async def get_books_of_pb_shelf(self, shelf_uuid):
      books = []
      book_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/shelves/{shelf_uuid}?page=1&sort_by=added_at&asc=false")
      books_json = book_data.json()
      books = books_json["user_books"]
      page_count = books_json["total_pages"]
      if page_count > 1:
        for i in range(2, page_count + 1):
          books_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/shelves/{shelf_uuid}?page={i}&sort_by=added_at&asc=false")
          books_json = books_data.json()
          books += books_json["user_books"]
      return books

  async def get_lists_of_user(self, pb_id):
    lists = []
    lists_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{pb_id}/created_lists?page=1")
    list_json = lists_data.json()
    lists = list_json["lists"]
    page_count = list_json["total_pages"]
    if page_count > 1:
      for i in range(2, page_count + 1):
        lists_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{pb_id}/created_lists?page={i}")
        lists_json = lists_data.json()["lists"]
        lists += lists_json
    return lists
  
  async def get_pdf_of_lists_of_user(self, pb_id, lists):
    filename = f"pdfs/lists_{pb_id}.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    c.setFont("HaniySenty", 12)
    width, height = letter
    y = height - 50
    
    for pb_list in lists:
      c.drawString(50, y, f"List name : {pb_list["name"]}")
      y -= 30
      desc = pb_list["description"]
      desc_lines = simpleSplit(desc, "Helvetica", 12, width - 100)
      c.drawString(50, y,f"Description : ")
      y -= 20
      for line in desc_lines:
        c.drawString(50, y, line)
        if y < 50:
          c.showPage()
          c.setFont("HaniySenty", 12)
          y = height - 50
        y -=20
      y -= 10
      books = await self.get_books_of_pb_list(pb_list["uuid"])
      for book in books:
        if y < 50:
          c.showPage()
          c.setFont("HaniySenty", 12)
          y = height - 50
        c.drawString(80, y,f"{book['title']} by {book["author_name"]}")
        y-=20
      c.showPage()
      c.setFont("HaniySenty", 12)
      y = height - 50

    c.save()
    return filename


  async def get_posts_of_user(self, pb_id):
    posts = []
    posts_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{pb_id}/activity_feed?feed_type=posts&page=1")
    post_json = posts_data.json()
    posts = post_json["feed_items"]
    page_count = post_json["total_pages"]
    if page_count > 1:
      for i in range(2, page_count + 1):
        posts_data = requests.get(f"https://prod-pagebound-api.onrender.com/api/v1/users/{pb_id}/activity_feed?feed_type=posts&page={i}")
        posts_json = posts_data.json()["feed_items"]
        posts += posts_json
        
    filename = f"pdfs/posts_{pb_id}.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    c.setFont("HaniySenty", 12)
    width, height = letter
    y = height - 50
    
    for post in posts:
      pb_post = post['resource']
      c.drawString(50, y, f"Book : {pb_post["forum_name"]} by {pb_post['author_name']}")
      y -= 20
      c.drawString(50, y, f"Title of post : {pb_post["title"]}")
      y -= 20
      c.drawString(50, y, f"Read Percentage : {pb_post["reading_update_percent"]}")
      y -= 30
      text = pb_post["content"]
      text_lines = simpleSplit(text, "Helvetica", 12, width - 100)
      for line in text_lines:
        c.drawString(80, y, line)
        if y < 50:
          c.showPage()
          c.setFont("HaniySenty", 12)
          y = height - 50
        y -=20
      y -= 20
      if y < 100:
        c.showPage()
        c.setFont("HaniySenty", 12)
        y = height - 50
    c.save()

    return filename
    


  # async def get_csv_of_books(self, user_id, books):
  #   filename = f"csv/library_{user_id}.csv"
  #   plop = xlwt.Workbook(encoding="utf-8")
  #   sheet = plop.add_sheet("sheet 1")
  #   columns = ["Title", "Author", "Status", "Add Date", "Read Date", "Total Page Count", "Format Read", "Overall Rating", "Plot Rating", "Character Rating", "Quality Rating", "Entertainment rating", "Review", "Shelves", "Owned"]
  #   for i in range(len(columns)):
  #     sheet.write(0, i, columns[i])

  #   for i in range(len(books)):
  #     book = books[i]
  #     title = book['title']
  #     author = book['author_name']
  #     if book['review'] != None:
  #       rating = book['review']["overall_rating"]
  #       review = book['review']['review']
  #       plot_rating = book['review']["plot_rating"]
  #       character_rating = book['review']["character_rating"]
  #       quality_rating = book['review']["quality_rating"]
  #       entertainment_rating = book['review']["entertainment_rating"]
  #     else:
  #       rating = ''
  #       review = ''
  #       plot_rating = ''
  #       character_rating = ''
  #       quality_rating = ''
  #       entertainment_rating = ''

  #     nb_read = len(book['reading_instances'])
  #     date_read = ''
  #     read_format = ''
  #     total_page_count = ''
  #     if nb_read > 0:
  #       for read_instance in book['reading_instances']:
  #         if read_instance['finished_reading_at_date'] != None:
  #           date_read += str(read_instance['finished_reading_at_date']) + ", "
  #         if read_instance['total_page_count'] != None:
  #           total_page_count += str(read_instance['total_page_count']) + ', '
  #         if read_instance['format'] != None:
  #           read_format += str(read_instance['format']) + ", "
  #     date_added = book['date_added']

  #     status = book['status']
  #     owned = book['owned']
  #     shelves = ", ".join(shelf["name"] for shelf in book["shelves"])
  #     owned = book['owned']
      
  #     sheet.write(i+1, 0, title)
  #     sheet.write(i+1, 1, author)
  #     sheet.write(i+1, 2, status)
  #     sheet.write(i+1, 3, date_added)
  #     sheet.write(i+1, 4, date_read)
  #     sheet.write(i+1, 5, total_page_count)
  #     sheet.write(i+1, 6, read_format)
  #     sheet.write(i+1, 7, rating)
  #     sheet.write(i+1, 8, plot_rating)
  #     sheet.write(i+1, 9, character_rating)
  #     sheet.write(i+1, 10, quality_rating)
  #     sheet.write(i+1, 11, entertainment_rating)
  #     sheet.write(i+1, 12, review)
  #     sheet.write(i+1, 13, shelves)
  #     sheet.write(i+1, 14, owned)

  #   plop.save(filename)

  #   return filename