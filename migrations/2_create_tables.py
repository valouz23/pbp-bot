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