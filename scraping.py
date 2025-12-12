import requests
from bs4 import BeautifulSoup

res = requests.get('https://pagebound.co/users/helebm?view=stats')
soup = BeautifulSoup(res.content, 'html.parser')
links = soup.find_all('a', href=True)
cleaned_links = []
for link in links:
  link_str = link["href"]
  if link_str.startswith('/books/'):
    cleaned_links.append(link_str)
print(cleaned_links)