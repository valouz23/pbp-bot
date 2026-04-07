from data_tools import create_table


create_table(
  "user_prompts",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("user_id", "INT"),
    ("prompt_id", "INT"),
    ("created_at", "VARCHAR(50) NOT NULL")
  ]
)

create_table(
  "user_badges",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("user_id", "INT"),
    ("badge_id", "INT"),
    ("created_at", "VARCHAR(50) NOT NULL")
  ]
)

create_table(
  "user_books",
  [
    ("id", "INT PRIMARY KEY NOT NULL AUTO_INCREMENT"),
    ("user_id", "INT"),
    ("book_id", "INT")
  ]
)