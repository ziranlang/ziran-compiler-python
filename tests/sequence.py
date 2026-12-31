"""Python attributes must not alias the backing array's element count."""

for seq in ([1, 2, 3], (1, 2, 3)):
    print(hasattr(seq, 'length'), getattr(seq, 'length', 'missing'))
    try:
        seq.length = 1
    except AttributeError as error:
        print(error)
    try:
        setattr(seq, 'length', 0)
    except AttributeError as error:
        print(error)
    try:
        delattr(seq, 'length')
    except AttributeError as error:
        print(error)
    print(seq)


class Items(list):
    pass


items = Items([1, 2, 3])
items.length = 1
print(len(items), items.length, getattr(items, 'length'), items.__dict__)
del items.length
print(hasattr(items, 'length'), len(items))
items.__dict__['length'] = 4
print(len(items), items.length)
items.__dict__ = {'length': 9}
print(items[2], len(items), items.length)


class Counts:
    @property
    def length(self):
        return len(self) + 7


class Mixed(Counts, list):
    @property
    def length(self):
        return super().length * 2


mixed = Mixed([1, 2, 3])
print(mixed.length, len(mixed))
try:
    mixed.length = 0
except AttributeError as error:
    print(error)


class Slot(list):
    __slots__ = ('length',)


class Closed(list):
    __slots__ = ()


slot = Slot([1, 2])
slot.length = 0
print(len(slot), slot.length)
del slot.length
print(hasattr(slot, 'length'))
closed = Closed([1])
try:
    closed.length = 0
except AttributeError as error:
    print(error)
print(len(closed))


class Pair(tuple):
    def length(self):
        return len(self) * 5


pair = Pair([1, 2])
print(pair.length(), getattr(pair, 'length')())

match mixed:
    case Mixed(length=value):
        print(value)
match [1, 2]:
    case list(length=value):
        print('unexpected attribute', value)
    case _:
        print('no length attribute')

for count in (-1, 0, 1, 2, 3, 7, 16, 17):
    print(b'abc' * count, count * b'', bytearray(b'xy') * count)

payload = b'\x00\xff\x80A' * 65
buffer = bytearray()
buffer.extend(payload)
print(buffer == payload, payload == bytes(buffer), buffer != payload[:-1])
for offset in (0, 128, -1):
    changed = buffer.copy()
    changed[offset] ^= 128
    print(payload == changed, changed != payload, bytes(changed) == payload)
with memoryview(buffer) as view:
    buffer.extend(b'')
    try:
        buffer.extend(b'x')
    except BufferError:
        print(view.tobytes() == payload)
    buffer += b''
    try:
        buffer += b'x'
    except BufferError:
        print(bytes(view) == payload)
for data in (bytearray(), bytearray(b'abc')):
    alias = data
    try:
        data += data
    except BufferError as error:
        print(error)
    data.extend(data)
    data += b'xyz'
    print(data is alias, bytes(data))
for data in (payload, buffer):
    print(data.find(0), data.find(255, 2), data.find(128, -4), data.find(255, -1000))
    print(data.find(1), data.find(0, len(data)), data.find(0, 2**32))
    try:
        data.find(300, 1.0)
    except TypeError as error:
        print(error)

# Index from either end across astral characters and explicit surrogate boundaries.
for text in ('', 'a🐍b🍋', chr(0xd800) + chr(0xdc00) + chr(0xffff), 'e\u0301'):
    print([ord(text[i]) for i in range(-len(text), len(text))])
    for i in (-len(text) - 1, len(text)):
        try:
            print(text[i])
        except IndexError as error:
            print(error)

class StringIndex:
    def __init__(self, value):
        self.value = value

    def __index__(self):
        return self.value


for index in (True, StringIndex(-2), StringIndex('a'), StringIndex(2**100), -2**63, 2**63):
    try:
        print('abc'[index])
    except (IndexError, TypeError) as error:
        print(error)


# Direct calls and saved methods must both use the subclass's Python fields.
class Stack(list):
    def length(self):
        return len(self) + 2

    def pop(self):
        return self[0]


stack = Stack([1, 2, 3])
measure, take = stack.length, stack.pop
print(stack.length(), stack.pop(), len(stack))
stack.length = 42
print(measure(), take(), stack.length, len(stack))


# Sequence comparisons coerce a rich result once. A bare comparison keeps it.
class Verdict:
    def __bool__(self):
        print('checking verdict')
        return True


class Key:
    def __eq__(self, other):
        return Verdict()


key = Key()
print(type(key == 1).__name__, [key] == [1], key in [1], key is not None)
