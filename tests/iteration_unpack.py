# The output container is fresh, while its elements may be shared or mutable.
shared = []
rows = [(shared, 1), (shared, 2), ([], 3)]
items = [item for item, number in rows if number < 3]
items[0].append('same')
print(items, items[0] is items[1], rows)
print(tuple((n, x) for x, n in rows), list(x for x, n in rows if n > 1))
print([list((x, y) for y in range(x)) for x in range(4)])
print([None for _ in ()], tuple(x for x in []))


def values():
    for index in range(4):
        print('yield', index)
        yield index


iterator = values()
try:
    print([10 // (1 - x) for x in iterator])
except ZeroDivisionError:
    print('remaining', list(iterator))
