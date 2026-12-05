import csv
tot = 0
for r in csv.reader(open("sales.csv")):
    if r[0] == "date":
        continue
    tot += float(r[2]) * float(r[3])
print("Total revenue: {:,.2f}".format(tot))
