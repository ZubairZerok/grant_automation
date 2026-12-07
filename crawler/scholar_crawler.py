from scholarly import scholarly

search_query = scholarly.search_author("M A Hossain")

author = next(search_query)

print(author)