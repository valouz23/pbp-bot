from data.DataHandler import DataHandler

DH = DataHandler()

def remove_useless_books():
  user_books = DH.basic_select("book_id", 'user_books')
  books = DH.basic_select("id", "book")
  for item in books:
    book_id = item["id"]
    if {"book_id": book_id} not in user_books:
      DH.basic_delete("book", f"id = {book_id}")
      print(book_id)


remove_useless_books()