from data_tools import basic_insert

lists = [
  ("Marvelous Minibeasts", "planktonn_marvelous_minibeasts", "de96e879-06cb-4bd4-bc18-38054ab13feb"),
  ("nice to meet you, I\\\'m Death", "planktonn_death_personified", "b39210a4-3779-4de6-b237-85bb5200bf29"),
  ("cooking is magic ✨", "planktonn_cooking_magic", "705a7248-539f-4540-be1e-eb71ce7a1104"),
  ("The Wonderful Works of T. Kingfisher", "planktonn_kingfisher", "4964753c-41ee-4829-83b2-2e909f7c3a7e"),
]

for item in lists:
  basic_insert("pb_list", "(name, badge_name, uuid)", f"('{item[0]}','{item[1]}','{item[2]}')")
