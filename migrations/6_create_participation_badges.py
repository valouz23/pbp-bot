from data_tools import basic_insert

badges = [
  ("first_quarter_participation", ":rose:", 1, "Participate in the bingo during the first quarter of the year, via the bingo bot"),
  ("second_quarter_participation", ":hyacinth:", 0, "Participate in the bingo during the second quarter of the year, via the bingo bot"),
  ("third_quarter_participation", ":tulip:", 0, "Participate in the bingo during the third quarter of the year, via the bingo bot"),
  ("first_quarter_participation_sparkly", ":rose: :sparkles:", 0, "Participation badge, but sparkling"),
  ("second_quarter_participation_sparkly", ":hyacinth: :sparkles:", 0, "Participation badge, but sparkling"),
  ("third_quarter_participation_sparkly", ":tulip: :sparkles:", 0, "Participation badge, but sparkling")
]

for item in badges:
  basic_insert("badge", "(name, discord_name, is_active, description)", f"('{item[0]}','{item[1]}','{item[2]}','{item[3]}')")
