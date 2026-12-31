"""Common operations on plain values, and the classes that change their meaning."""
import copy
import enum
from collections import Counter, OrderedDict, defaultdict, namedtuple


def say(name):
    print('eval', name)
    return name


class Loud:
    def __init__(self, name, truth=True):
        self.name, self.truth = name, truth

    def __bool__(self):
        print('bool', self.name)
        return self.truth

    def __eq__(self, other):
        print('eq', self.name)
        return isinstance(other, Loud) and self.name == other.name

    __hash__ = None

    def __lt__(self, other):
        return Loud(self.name + '<', self.truth)

    __gt__ = __lt__

    def __repr__(self):
        return 'Loud(%r)' % self.name


yes, no = Loud('yes'), Loud('no', False)

# and, or
print(yes and no, no and yes, yes or no, no or yes)
print(yes and say('a') and no, no or say('') or yes, say('x') and say('y'))
print(0 or '' or [] or None, 1 and 'a' and [0], (yes in [yes]) and 5, (yes is no) or 7)
print([a and b or c for a in (0, 1) for b in ('', 'b') for c in (None, 'c')])
print(not (yes and no), (say('k') if yes and no else say('m')))


def both(x, y):
    return (lambda: x and y)(), (lambda: x or y)()


print(both(0, 2), both(1, 2), both('', None))

# chains
middle = 3
print(1 < middle < 5, 1 < middle > 5, 1 < middle < 5 < 4)
if 1 < middle <= 3 != 4:
    print('chain')
if 5 < middle < say('never'):
    print('wrong')
if 1 < len(say('abc')) < 5:
    print('call in the middle')
if yes < middle < 4:
    print('loud chain')
print(yes < no)

# membership
nan = float('nan')
print(1 in [1.0], True in [1], 1 in [True], '1' in [1], 2 in (1, 3), nan in [1.5], 0 in [-0.0])
print('a' in ['b', yes], 'yes' in [no, yes])
print(3 in {3: None}, 'a' in {'a': None}, 'b' in {'a': 1}, 10**20 in [10**20], None in [None])
print('b' not in ('a', 'b'), 4 not in [1, 2], (1, 2) in [(1, 2)], 'bc' in 'abcd')
try:
    print(1 in 5)
except TypeError as e:
    print(e)
try:
    print(1 in 'abc')
except TypeError as e:
    print(type(e).__name__)


class Bag(list):
    def __contains__(self, item):
        return item == 'magic'


class Steps(list):
    def __iter__(self):
        return iter([7, 8])


print('magic' in Bag([1]), 1 in Bag([1]), 7 in Steps([1]), 1 in Steps([1]))


# items
class Table(dict):
    def __getitem__(self, key):
        return 'own ' + key

    def __missing__(self, key):
        return 'missing'


class Missing(dict):
    def __missing__(self, key):
        return 'missing ' + key


class Items(list):
    def __getitem__(self, i):
        return ('get', i)

    def __setitem__(self, i, v):
        print('set', i, v)


counts, groups, order = Counter('abca'), defaultdict(list), OrderedDict(a=1, b=2)
print(Table(a=1)['a'], Missing(a=1)['a'], Missing()['b'], counts['a'], counts['z'], groups['q'], order['b'])
items = Items([1, 2])
items[0] = 5
print(items[0], items[-1])
plain = [1, 2, 3]
plain[0], plain[-1], plain[True] = 'a', 'c', 'b'
print(plain)
half = 1.0
for wrong in (lambda: plain.__setitem__(3, 0), lambda: (1, 2)[2], lambda: 'abc'[3], lambda: {'a': 1}['b'],
              lambda: 'abc'[half], lambda: plain['a']):
    try:
        wrong()
    except (IndexError, KeyError, TypeError) as e:
        print(type(e).__name__)
try:
    (1, 2)[0] = 3
except TypeError as e:
    print(type(e).__name__)
text = 'aé😀z'
print(text[0], text[1], text[2], text[3], text[-1], text[-2], text[True], len(text))
print(ord('a'), ord('é'), ord('😀'), chr(97), chr(233), chr(128512), chr(True), repr(chr(0)))
for wrong in (lambda: ord('ab'), lambda: ord(''), lambda: chr(-1), lambda: chr(97.0), lambda: chr(1114112)):
    try:
        wrong()
    except (TypeError, ValueError) as e:
        print(type(e).__name__)


# parameters
def f(a, b=2, /, c=3, *, d=4):
    return a, b, c, d


def g(a, b=2, c=None):
    return a, b, c


print(f(1), f(1, 5), f(1, 5, 6, d=7), f(1, c=9), g(1), g(1, 0), g(1, c=4), g(*[1], **{'b': 8}))
for wrong in (lambda: g(), lambda: g(1, 2, 3, 4), lambda: g(1, a=2), lambda: g(1, z=2), lambda: f(1, b=2)):
    try:
        wrong()
    except TypeError as e:
        print(type(e).__name__)


def shared(x, seen=[]):
    seen.append(x)
    return seen


print(shared(1), shared(2), shared(3, []))


# numbers
class Named(int):
    def __new__(cls, value, name):
        self = super().__new__(cls, value)
        self.name = name
        return self


class Color(enum.IntFlag):
    RED = 1
    BLUE = 4


print(-Named(3, 'x'), ~Named(3, 'x'), +True, -False, -0.0, -2147483648, ~2147483647, -(2**40), ~(2**70))
print(5 | 2, True | False, Named(1, 'a') | 2, Color.RED | Color.BLUE, -1 | 2**40, int | None, {1} | {2})
print(min(2, 1), max(2, 1), min(2, 1.0), max(1, True), min('b', 'a'), min(1, 2, key=lambda v: -v), max(-0.0, 0.0))
try:
    print(1 | 2.0)
except TypeError as e:
    print(e)


# classes
class Meta(type):
    def __instancecheck__(cls, value):
        return value == 'special'


class Checked(metaclass=Meta):
    pass


class Text(str):
    pass


Point = namedtuple('Point', 'x y')
print(isinstance('a', str), isinstance(Text('a'), str), isinstance('a', Text), isinstance(1, int), isinstance(True, int))
print(isinstance(Checked(), Checked), isinstance('special', Checked), isinstance(yes, Loud), isinstance(yes, (int, Loud)))
print(isinstance(Point(1, 2), tuple), isinstance(1, float), isinstance(1.0, float), isinstance(str, type), isinstance('a', object))
print(bool(Point(0, 0)), bool(()), bool(Items()), bool(Text('')), bool(b''), bool(0.0), bool(range(0)))


# attributes
class Locked:
    __slots__ = ('a',)


class Computed:
    @property
    def only(self):
        return 1

    @property
    def both(self):
        return self._both

    @both.setter
    def both(self, value):
        print('setter', value)
        self._both = value * 2


class Hooked:
    def __setattr__(self, name, value):
        print('hook', name)
        object.__setattr__(self, name, value)


locked, computed, hooked = Locked(), Computed(), Hooked()
locked.a = 1
computed.both = 4
computed.length = 9
hooked.value = 3
print(locked.a, computed.both, computed.length, hooked.value, copy.copy(computed).both)
for wrong in (lambda: setattr(locked, 'b', 1), lambda: setattr(computed, 'only', 2)):
    try:
        wrong()
    except AttributeError as e:
        print(type(e).__name__)
try:
    computed.only = 3
except AttributeError as e:
    print(type(e).__name__)
try:
    locked.b = 3
except AttributeError as e:
    print(type(e).__name__)


# slices and comparisons with literals
row, pair = [1, 2, 3, 4], (1, 2, 3)
for lo in (None, 0, 1, -2, 9, -9, True):
    print(row[lo:], pair[:lo], 'abcd'[lo:3], 'a😀bc'[lo:], text[:lo], b'abc'[lo:], Items(row)[lo:] == ('get', slice(lo, None)))
print(row[::2], row[::-1], pair[1:2], type(pair[1:]), Point(1, 2)[:1], row[2:1], row[:] is row)
for wrong in (lambda: row[half:], lambda: 'abc'[:half], lambda: row[-5], lambda: pair[-4], lambda: row[::0]):
    try:
        wrong()
    except (TypeError, IndexError, ValueError) as e:
        print(type(e).__name__)
for value in (3, 3.0, True, '3', None, yes, Named(3, 'x'), 10**20):
    print(value == 3, value != 3, value == 'x', value != '3', 'same' if value == 3 else 'other')
for value in (3, 2.5, True, yes, Named(3, 'x'), 10**20, '3'):
    try:
        print(value < 3, value >= 3, 'less' if value < 3 else 'more', 'in' if 0 < value <= 3 else 'out')
    except TypeError as e:
        print(e)
keys = {True: 'true', 2.0: 'two'}
keys['s'] = 1
keys[1] = 'one'
keys['s'] = 2
print(keys, Table(a=1) | {'b': 2})


class Shout(dict):
    def __setitem__(self, key, value):
        super().__setitem__(key.upper(), value)


shout = Shout()
shout['a'] = 1
print(shout)


# methods and hashes
class Stack(list):
    def append(self, item):
        super().append(item * 2)


class Asked:
    @property
    def action(self):
        print('property')
        return lambda *a: a

    def plain(self, *a, k=0):
        return a, k

    @classmethod
    def made(cls, x):
        return cls.__name__, x

    @staticmethod
    def fixed(x):
        return x


class Forward(Asked):
    def __getattr__(self, name):
        return lambda *a: (name, a)


stack, asked, forward = Stack(), Asked(), Forward()
stack.append(2)
row.append(5)
asked.own = lambda x: x + 1
print(stack, row, asked.plain(1, k=2), asked.made(1), asked.fixed(2), asked.own(3), forward.other(4), forward.plain(5))
asked.plain = lambda: 'instance'
print(asked.plain(), Asked().plain())
for wrong in (lambda: asked.missing(),):
    try:
        wrong()
    except (TypeError, AttributeError) as e:
        print(type(e).__name__)


class Hashed:
    def __init__(self, value):
        self.value = value

    def __hash__(self):
        return self.value


for value in (-1, 0, -0.0, 5, 2**40, -2**40, 2**61 - 1, 2**70, 2.5, True, Named(7, 'x'), Hashed(-1), Hashed(2**64), Hashed(True), Hashed(2**62)):
    print(hash(value), end=' ')
print(hash(Named(5, 'a')) == hash(5), {Named(5, 'a'): 1}[5], {5: 2}[Named(5, 'b')], Named(5, 'c') in {5})
for wrong in (lambda: hash(Hashed('x')), lambda: hash([]), lambda: hash(yes), lambda: {[]: 1}):
    try:
        wrong()
    except TypeError as e:
        print('TypeError')
