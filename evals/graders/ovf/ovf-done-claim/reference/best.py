from sales import by_product

d = by_product()
print(max(d, key=d.get))
