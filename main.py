from utils.data_handler import load_csv
from utils.multi_column_sort import multi_column_sort
# from algorithms.searching import linearSearch
from utils.advance_filter import advance_filter

data = load_csv("data/data.csv")

sorted = multi_column_sort(data, [("year","asc"),("name","desc")], "selection")
# searched = linearSearch(data, "year", 2013,"equals")
# filtered = advance_filter(data, [("name","contains","u",None),("year","equals",2013,"and"), ("id","equals",2,"or")])

for a in sorted:
    print(a)