"""Truth tests of conditions, byte translation and integers read with a base."""
import asyncio


class Truth:
    def __init__(self, name, value):
        self.name, self.value = name, value

    def __bool__(self):
        print('bool', self.name)
        return self.value


class Odd:
    def __eq__(self, other):
        return Truth('eq', False)

    def __lt__(self, other):
        return []

    def __contains__(self, other):
        return [1]


t, f = Truth('t', True), Truth('f', False)
if t and f:
    print('and')
if f or t:
    print('or')
if not (t and not f) or (f and t):
    print('nested')
else:
    print('else')
while f or not t:
    print('never')
print('yes' if f and t else 'no', 'yes' if not f else 'no')
print((t and f) is f, (f or t) is t, not (f or f))
o = Odd()
if o == 1:
    print('eq true')
elif o < 1 or 2 in o:
    print('in')
if 1 < 2 < 3 and not 3 < 2 < 1:
    print('chain')
print([n for n in range(12) if n % 2 and n > 3 or not n], [n for n in 'abc' if n not in 'b' if n is not None])
if (n := 5) > 3 and (m := n + 1):
    print(n, m)
for value in (None, 0, '', [], (), {}, set(), 0.0, -0.0, float('nan'), 1, 'a', [0], b'', b'0', range(0), 1 << 80):
    if value and True:
        print('truthy', value)
    if not value:
        print('falsy', value)
try:
    assert t and f, 'both'
except AssertionError as exc:
    print(exc)
match 5:
    case x if x > 5 or not x:
        print('wrong')
    case x if x and x is not None:
        print('guard', x)


def gen():
    if (yield 1) and (yield 2):
        yield 'both'
    while True:
        if not (yield 3):
            yield 4


g = gen()
print(next(g), g.send(1), g.send(1), g.send(0), g.send(0), g.send(0), g.send(0))


async def value(x):
    print('await', x)
    return x


async def main():
    if await value(1) and not await value(0) or await value(9):
        print('async')
    if await value(0) or await value(''):
        pass
    print('x' if await value(2) and await value(3) else 'y', [i for i in range(4) if await value(i) and i != 2])


asyncio.run(main())
fs = [lambda: i for i in range(3) if i or not i]
print([fn() for fn in fs])

data = bytes(range(256))
swap = bytes(255 - i for i in range(256))
print(data.translate(swap) == data[::-1], data.translate(None, b'\x00abc')[:5], len(data.translate(None, data)))
print(bytearray(b'hello').translate(swap, b'l'), b'hello'.translate(None, delete=b'l'), b''.translate(swap), bytearray(b'a').translate(None))
source = bytearray(b'xy')
other = source.translate(None)
other[0] = 65
print(source, other, type(other).__name__, type(b'a'.translate(None)).__name__)
for args in ((b'ab',), (5,), (None, 'a')):
    try:
        print(b'hello'.translate(*args))
    except (TypeError, ValueError) as exc:
        print(type(exc).__name__, exc)
for text, base in (('1' * 32, 2), ('1' * 53, 2), ('1' * 54, 2), ('1' * 47 + '0', 2), ('z' * 9, 36), ('z' * 10, 36), ('Z' * 40, 36),
                   ('-' + 'f' * 13, 16), ('-ff_ff', 16), ('0x1F', 0), ('0b101', 0), ('0o17', 8), ('0', 0), ('-0', 2), ('b1', 16),
                   ('0b1', 16), ('6' * 60, 7), ('0' * 70 + '1', 3), (b'1010', 2), (bytearray(b' 77 '), 8), ('12', 2), (b'\xff', 16),
                   ('1' * 47 + '2', 2), ('1_', 2), ('', 2), ('9' * 5000, 11), ('9' * 5000, 32), ('8' * 5000, 7), ('00', 0), ('01', 0)):
    try:
        print(base, int(text, base) if len(text) < 100 else hash(int(text, base)))
    except ValueError as exc:
        print(str(exc)[:90])
