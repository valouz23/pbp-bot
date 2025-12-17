from data_tools import get_genre
from data_tools import basic_insert

list_card_prompts = {
  "main": [
    "Rate a book 5 stars",
    "From J&Ls favourites shelves",
    "Special event badge",
    "From a list someone else made",
    "Read in the place it was inspired by",
    "Be the first to post in a forum",
    "Champion in Side Quest",
    "Read in a cool location",
    "New Main Quest Badge",
    "Published before 2000",
    "Someone else\'s \'My Taste\'",
    "PB Readalong book",
    "Complete your reading goal",
    "Level up",
    "Buddy read",
    "Completionist in Side Quest",
    "Bingo in a Mini Board",
    "Long-term TBR book",
    "Complete a Mini Board",
    "Gold in Main Quest",
    "Based on a 1 star review",
    "All Special Event badges",
    "Released in 2026",
    "With food, then make that food",
    "From a Quest you\'re not in"
  ],
  "classics": [
    "More than 400 pages",
    "Mythological",
    "Latin American Author",
    "One you had to read in school",
    "Gothic",
    "Less than 200 pages",
    "Debated Author",
    "British Author",
    "Russian"
  ],
  "fantasy": [
    "Extreme Weather",
    "Found Family",
    "Death Personified",
    "Immortality as a theme",
    "The one you\'re scared of!",
    "Magical Books",
    "Magic with Colour",
    "A different world",
    "Animal Companion"
  ],
  "horror": [
    "Cosmic",
    "Mermaids After Dark",
    "Cannibalism",
    "Queer",
    "Haunted House",
    "Botanical",
    "Horrors From Beyond",
    "Witches",
    "Folk"
  ],
  "litfic": [
    "Dysfunctional Family",
    "Prominently Featured City",
    "Motherhood",
    "Japanese Fiction",
    "Pretty Cover",
    "Romance Subplot",
    "Power of Friendship",
    "Coming of Age",
    "Unlikeable MC"
  ],
  "mystery": [
    "Arsehole Victim",
    "You solved the mystery before the end",
    "Forest Setting",
    "Paranormal",
    "Incompetent Police",
    "Red Herring",
    "Know the killer from the start",
    "Famous Detective",
    "Nordic Countries"
  ],
  "non-fic": [
    "Animals",
    "The story of [niche object]",
    "Nature",
    "Self-Development",
    "Memoir",
    "History",
    "Social Movement",
    "Science",
    "True Crime"
  ],
  "retellings": [
    "Frankenstein",
    "Greek Myth",
    "Snow White",
    "Shakespeare",
    "Favourite Childhood Fairytale",
    "Beauty and the Beast",
    "Little Mermaid",
    "Cinderella",
    "Grimm Brothers"
  ],
  "romance": [
    "Forbidden Love",
    "Billionaire",
    "Plus-sized MC",
    "Ennemise to Lovers",
    "Fake Dating",
    "Small Town",
    "Poly/Why Choose",
    "Queer Leads",
    "Age Gap"
  ],
  "sci-fi": [
    "Clones",
    "Mega structures",
    "Video Games",
    "Robot Character",
    "Aliens",
    "Time Travel",
    "Alternate History",
    "Dystopian",
    "Simulation"
  ],
  "smut": [
    "Omegaverse",
    "Creature",
    "Shifter x Human",
    "BDSM",
    "Humanoid Monster",
    "Inanimate Objects",
    "Fictional Adult-Content Stars",
    "Threesome",
    "Taboo Topic"
  ]
}

for key in list_card_prompts.keys():
  genre_id = get_genre(key)
  i=1
  for desc in list_card_prompts[key]:
    basic_insert("prompt", "(description, spot, genre_id)", f"(\"{desc}\", \"{i}\", \"{genre_id}\")")
    i+=1