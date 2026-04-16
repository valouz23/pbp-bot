from data_tools import create_table

create_table(
  "genre",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("name", "VARCHAR(25)"),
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
    ("pb_id", "VARCHAR(50)"),
    ("dm_consent", "BOOLEAN")
  ]
)

create_table(
  "book",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("title", "VARCHAR(250)"),
    ("author", "VARCHAR(50)"),
    ("published_year", "VARCHAR(10)"),
    ("uuid", "VARCHAR(100)")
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
    ("badge_name", "varchar(100) NOT NULL"),
    ("uuid", "VARCHAR(250) NOT NULL")
  ]
)

create_table(
  "pb_list_books",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("list_id", "INT NOT NULL"),
    ("book_uuid", "VARCHAR(100)"),
  ]
)

create_table(
  "points",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("user_id", "INT NOT NULL"),
    ("nb_point", "INT NOT NULL"),
    ("created_at", "VARCHAR(50) NOT NULL")
  ]
)

create_table(
  "hello_gif",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("url", "VARCHAR(500) NOT NULL")
    ("name", "VARCHAR(100)")
  ]
)