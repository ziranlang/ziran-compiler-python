from contextlib import redirect_stdout
from io import StringIO


class Marker:
    def __str__(self):
        print('hook', end='!')
        return 'marker'


class Broken:
    def __str__(self):
        raise ValueError('stop')


for value in ('a\x00λ', '', None, False, True, -0.0, 0, 1.25, 2**53 + 1,
              -2**63, 2**63, 10**100, [1, 'two']):
    print(value)
    print('value', value, 7, None, False)
    print(value, sep=None, end='|')
    print(value, value, sep=' → ', end=None)
print()
print('before', Marker(), 'after')
try:
    print(2**61, 7, Broken(), 'missing', sep=':')
except ValueError as error:
    print(str(error))
text = 'redirected'
with redirect_stdout(StringIO()) as out:
    print(text)
    print(12, -0.0, False, None, flush=True)
print(repr(out.getvalue()))
