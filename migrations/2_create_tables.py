from data_tools import create_table

create_table(
  "genre",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("name", "VARCHAR(25)"),
    ("emoji", "VARCHAR(50)")
  ]
)

create_table(
  "prompt",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("description", "VARCHAR(250)"),
    ("spot", "INT"),
    ("genre_id", "INT")
  ]
)

create_table(
  "user",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("name", "VARCHAR(50)"),
    ("pb_name", "VARCHAR(50)"),
    ("pb_id", "VARCHAR(50)")
  ]
)

create_table(
  "book",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("title", "VARCHAR(250)"),
    ("author", "VARCHAR(50)"),
    ("published_year", "VARCHAR(10)")
  ]
)

create_table(
  "badge",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("name", "VARCHAR(50)"),
    ("discord_name", "VARCHAR(50)"),
    ("is_active", "BOOLEAN"),
    ("description", "VARCHAR(250)")
  ]
)

create_table(
  "greenbooks",
  [
    ("book_id", "INT")
  ]
)

create_table(
  "word",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("str", "VARCHAR(50) NOT NULL"),
    ("user_id", "INT NOT NULL")
  ]
)

create_table(
  "pb_list",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("name", "VARCHAR(250) NOT NULL"),
    ("badge_name", "varchar(100) NOT NULL,")
  ]
)

create_table(
  "pb_list_books",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("list_id", "INT NOT NULL"),
    ("book_id", "INT NOT NULL,"),
    ("list_uuid", "varchar(100) NOT NULL")
  ]
)

# CREATE TABLE pb_list (
# 	id INT auto_increment NOT NULL,
# 	name varchar(250) NOT NULL,
# 	badge_name varchar(100) NOT NULL,
# 	CONSTRAINT pb_list_pk PRIMARY KEY (id)
# )

# CREATE TABLE pb_list_books (
# 	id INT auto_increment NOT NULL,
# 	list_id INT NOT NULL,
# 	book_id INT NOT NULL,
# 	CONSTRAINT pb_list_books_pk PRIMARY KEY (id)
# )