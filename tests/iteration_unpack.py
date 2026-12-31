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

# Overridden iteration takes precedence over the underlying element slots.
class Row(list):
    def __iter__(self):
        yield self[1]
        yield self[0]


pairs = [Row([1, 2]), [3, 4], (5, 6), 'ab']
print([(left, right) for left, right in pairs])
for [left, right] in pairs:
    print(left, right)
print([x for x, x in pairs])
print([f() for f in [lambda: (x, y) for x, y in pairs]])
print([(a, b) for a, b in pairs for a, b in [(b, a)]])
print([(first, mid, last) for first, *mid, last in [(1, 2), (3, 4, 5, 6)]])

# A failed row must not partially replace either loop variable.
for bad in ((9,), (8, 7, 6), 5):
    try:
        for a, b in [(1, 2), bad]:
            pass
    except (ValueError, TypeError) as error:
        print(a, b, str(error))

# Targets with side effects must snapshot the inputs before writing.
seq = [7, 8]
for seq[1], seq[0] in [seq]:
    print(seq)

# Tuple rows must retain their values across subsequent advances.
for start in (2**53 - 2, -(2**53) - 1, 2**70, -3):
    it = enumerate('abcd', start=start)
    saved = next(it)
    print(list(it), saved, type(saved).__name__)
source = iter('abc')
z = zip(source, range(2), strict=True)
first, second = next(z), next(z)
print(first, second, type(first).__name__)
try:
    next(z)
except ValueError as error:
    print(error, next(source, None))

# Only newly created tuple storage is owned by the literal. Starred sources
# and explicit tuple() arguments retain their type and independent storage.
source = [1, 2]
expanded = (0, *source, *(x for x in [3, 4]))
converted = tuple(source)
source.append(5)
print(expanded, converted, source, type(expanded) is tuple)
print([(*row, i) for i, row in enumerate([source, [], ('a',)])])

# Repeated literal choices invoke equality in source order on every iteration.
class Pick:
    def __eq__(self, value):
        print('eq', value)
        return [1] if value == 'yes' else []


choices = [Pick(), 'yes', None, Pick()]
print([i for i, x in enumerate(choices) if x is not None and x in ('no', 'no', 'yes')])
print([i for i, x in enumerate(choices) if x not in ('yes', 'no')])
print([i for i, x in enumerate(choices) if x is None])
print([i for i, x in enumerate(choices) if x == 'no'])

# The starred result is a fresh list even when it receives the whole input.
for row in ([1, 2, 3, 4], (1, 2), Row([8, 9]), 'ab'):
    *whole, = row
    *prefix, last = row
    first, *suffix = row
    first, *middle, last = row
    whole.append('extra')
    print(list(row), whole, prefix, suffix, middle, first, last)
for size in (2, 3, 1000):
    *prefix, penultimate, last = iter(range(size))
    print(len(prefix), prefix[:2], penultimate, last)
for seq in ([], [1], iter([1])):
    try:
        left, *middle, right = seq
    except ValueError as error:
        print(error)

# Distinguish missing iteration from an error raised by a real iterator.
class Broken:
    def __iter__(self):
        raise TypeError('from __iter__')


for bad in (None, 2.0, 3, Broken()):
    try:
        for a, b in [bad]:
            pass
    except TypeError as error:
        print(error)
    try:
        print([*bad])
    except TypeError as error:
        print(error)
    try:
        print(1 in bad)
    except TypeError as error:
        print(error)
    try:
        print(''.join(bad))
    except TypeError as error:
        print(error)


def broken_step():
    yield 'one'
    raise TypeError('from next')


for operation in (lambda: ''.join(broken_step()), lambda: 'two' in broken_step()):
    try:
        operation()
    except TypeError as error:
        print(error)

# enumerate obtains its start and source once, and resumes after a failed step.
class Index:
    def __index__(self):
        print('index')
        return 42


class Source:
    def __iter__(self):
        print('iter')
        return iter([1, 2])


it = enumerate(Source(), Index())
print(iter(it) is it, next(it), list(it), next(it, 'end'))
print([x for x in enumerate(Source(), Index())])


class Retry:
    def __init__(self):
        self.steps = iter([1, 2, 3])

    def __iter__(self):
        return self

    def __next__(self):
        x = next(self.steps)
        if x == 2:
            raise ValueError('again')
        return x


it = enumerate(Retry(), start=7)
print(next(it))
try:
    next(it)
except ValueError as error:
    print(error)
print(next(it, 'missing'), next(it, 'end'))

# sorted consumes every item before comparing and preserves equal-key order.
seen = []


class Entry:
    def __init__(self, rank, label):
        self.rank, self.label = rank, label
        seen.append(label)

    def __lt__(self, other):
        assert len(seen) == 4
        return self.rank < other.rank


entries = sorted(Entry(rank, label) for rank, label in [(2, 'a'), (1, 'b'), (2, 'c'), (1, 'd')])
print(seen, [entry.label for entry in entries])
print(sorted(x for x in ('é', 'a', '😀', 'é') if x != 'a'))
print(sorted(i for i in range(0)))
print(sorted((i for i in range(4)), reverse=True))


def consume(sorted):
    return sorted(x for x in (4, 1, 9))


saved = consume(lambda it: it)
print(type(saved).__name__, next(saved), list(saved))

# Literal join exhausts its generator before inspecting any of its items.
print(':'.join(str(i * j) for i in range(4) for j in range(i) if j != 1))
print(b''.join(x for x in []))
shared = bytearray(b'a')


def change(i):
    shared[0] += 1
    return shared


print(b'-'.join(change(i) for i in range(3)))
seen = []
try:
    ''.join(seen.append(i) for i in range(3))
except TypeError:
    print('exhausted', seen)
try:
    b''.join(1 // i for i in (1, 0))
except ZeroDivisionError:
    print('producer failed first')


def stop():
    raise StopIteration('stop')


try:
    ''.join(stop() for i in range(1))
except RuntimeError as error:
    print(error)
try:
    ''.join(x for x in stop())
except StopIteration as error:
    print(error)


class First:
    def join(self, items):
        return next(items)


print(First().join(1 // i for i in (1, 0)))


class Text(str):
    def __str__(self):
        return 'override'


parts = ['a', Text('b')]
print('/'.join(parts), str(parts[1]))
for sep, items in [('', ['a', 1]), (b'', [b'a', 'b'])]:
    try:
        sep.join(iter(items))
    except TypeError as error:
        print(error)


class NoIterator:
    def __iter__(self):
        raise StopIteration('outer iterator')


try:
    ''.join(x for x in NoIterator())
except StopIteration as error:
    print(error)

try:
    sorted(stop() for i in range(1))
except RuntimeError as error:
    print(error)
try:
    sorted(x for x in NoIterator())
except StopIteration as error:
    print(error)
try:
    print([x for x, y, z in enumerate(['one'])])
except ValueError as error:
    print(error)
print([(i, j, x) for i, row in enumerate([[1], [2, 3]]) for j, x in enumerate(row)])
try:
    list(stop() for x in (1,))
except RuntimeError as error:
    print(error)
try:
    tuple(stop() for x in (1,))
except RuntimeError as error:
    print(error)

# Element comparisons can extend or shrink either side during equality.
class Resize:
    def __eq__(self, other):
        if action == 'grow':
            left.append(4)
            right.append(5)
        elif action == 'shrink':
            left.pop()
        elif action == 'both':
            left.clear()
            right.clear()
        return True


for action in ('grow', 'shrink', 'both', 'same'):
    left = [Resize(), 2]
    right = [None, 2]
    print(action, left == right, len(left), len(right))
for size in (0, 1, 511, 2049):
    left = list(range(size))
    right = list(range(size))
    print(left == right, tuple(left) == tuple(right), left == tuple(right))
    if size:
        right[-1] = -1
        print(left != right, tuple(left) != tuple(right))

# Direct flat enumeration may recycle the internal pair. Public rows must
# still survive later advances, including through an alias or saved iterator.
numbered = enumerate
for start in (2**53 - 1, -2**53 - 1, 2**81):
    print([(i, x) for i, x in numbered('abc', start)])
    print([pair for pair in numbered('abc', start)])
    it = numbered('abc', start)
    first = next(it)
    print([(i, x) for i, x in it], first)
print([(i, j, x) for i, s in numbered(('ab', 'cd')) for j, x in numbered(s, i)])
print([i for i, x in numbered([0, -0.0, 1, -3, 1.25, float('nan'), 2**85]) if x])
print([i for i, x in numbered(Source(), Index())])
