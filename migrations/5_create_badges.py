from data_tools import basic_insert

badges = [
  ("main_bingo", ":trophy:", 1, "Get bingo on the main board"),
  ("main_fullcard", ":trophy: :sparkles:", 1, "Ticking everything on the main board"),
  ("classics_bingo", ":classical_building:", 1, "Get bingo on the classics board"),
  ("classics_fullcard", ":classical_building: :sparkles:", 1, "Ticking everything on the classics board"),
  ("fantasy_bingo", ":crystal_ball:", 1, "Get bingo on the fantasy board"),
  ("fantasy_fullcard", ":crystal_ball: :sparkles:", 1, "Ticking everything on the fantasy board"),
  ("horror_bingo", ":ghost:", 1, "Get bingo on the horror board"),
  ("horror_fullcard", ":ghost: :sparkles:", 1, "Ticking everything on the horror board"),
  ("litfic_bingo", ":fire:", 1, "Get bingo on the litfic board"),
  ("litfic_fullcard", ":fire: :sparkles:", 1, "Ticking everything on the litfic board"),
  ("mystery_bingo", ":bust_in_silhouette:", 1, "Get bingo on the mystery board"),
  ("mystery_fullcard", ":bust_in_silhouette: :sparkles:", 1, "Ticking everything on the mystery board"),
  ("non-fic_bingo", ":rocket:", 1, "Get bingo on the non-fic board"),
  ("non-fic_fullcard", ":rocket: :sparkles:", 1, "Ticking everything on the non-fic board"),
  ("retellings_bingo", ":fairy:", 1, "Get bingo on the retellings board"),
  ("retellings_fullcard", ":fairy: :sparkles:", 1, "Ticking everything on the retellings board"),
  ("romance_bingo", ":anatomical_heart:", 1, "Get bingo on the romance board"),
  ("romance_fullcard", ":anatomical_heart: :sparkles:", 1, "Ticking everything on the romance board"),
  ("sci-fi_bingo", ":space_invader:", 1, "Get bingo on the smut board"),
  ("sci-fi_fullcard", ":space_invader: :sparkles:", 1, "Ticking everything on the smut board"),
  ("smut_bingo", ":peach:", 1, "Get bingo on the smut board"),
  ("smut_fullcard", ":peach: :sparkles:", 1, "Ticking everything on the smut board"),
  ("testing", ":test_tube:", 0, "Helped with beta testing the bot"),
  ("sparkly_testing", ":lab_coat:", 0, "Helped with designing the bot"),
  ("every_genre", ":art:", 1, "Read from every mini genre board"),
  ("goosie_coffee", ":coffee:", 0, "Bought Goosie a coffee"),
  ("ruby_read", ":heart:", 1, "Read more than a 100 books"),
  ("sapphire_read", ":blue_heart:", 1, "Read more than 50 books"),
  ("emerald_read", ":green_heart:", 1, "Read more than 25 books"),
  ("diamond_read", ":grey_heart:", 1, "Read more than 10 books"),
  ("gold_read", ":yellow_heart:", 1, "Read more than 5 books"),
]

for item in badges:
  basic_insert("badge", "(name, discord_name, is_active, description)", f"('{item[0]}','{item[1]}','{item[2]}','{item[3]}')")
