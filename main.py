from utils.data_handler import load_csv
from utils.multi_column_sort import multi_column_sort

data = load_csv("data/data.csv")

sorted = multi_column_sort(data, [("year","desc"),("name","desc")], "bubble")

for a in sorted:
    print(a)