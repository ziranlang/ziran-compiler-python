from decimal import Context, Decimal, Inexact, localcontext

for precision in (1, 7, 28):
    c = Context(prec=precision, Emin=-12, Emax=12)
    c.clear_traps()
    for text in ('0.99999999999999999999', '1.00000000000000000001', '1.99999',
                 '2', '4', '7.99999', '8', '9.99999', '1E-25', '0', '-0', 'sNaN'):
        x = Decimal(text)
        c.clear_flags()
        print(x, c.ln(x), x.log10(context=c), c.sqrt(x), c.exp(x))
        print(sorted(k.__name__ for k, v in c.flags.items() if v))

# Extracted methods retain their original receiver across later operations.
x = Decimal('2.25')
y = Decimal('4.00')
root = x.sqrt
plus = y.__add__
print(y.sqrt(), root(), plus(x), x.copy_negate(), x.real is x)

# Reuse a coefficient across exponents and different trap settings.
c = Context(prec=9)
print(c.ln(Decimal('7.25')), c.log10(Decimal('725E+1')))
c.clear_flags()
c.traps[Inexact] = True
try:
    c.log10(Decimal('72.5'))
except Inexact:
    print(c.flags[Inexact])

# Reprice a cash flow at changing precision, then tighten the allowed range.
rate = Decimal('-0.0425')
principal = Decimal('12500.00')
c.clear_traps()
for precision in (6, 18, 9, 6):
    c.prec = precision
    c.clear_flags()
    discount = c.exp(rate)
    print(c.multiply(principal, discount), c.ln(discount), c.Etiny(), c.Etop())
    print(c.next_minus(discount), c.next_plus(discount), c.flags[Inexact])
for limit in (2, 6, 12, 2):
    c.Emin = -limit
    c.Emax = limit
    c.clear_flags()
    print(c.exp(Decimal('-25')), c.exp(Decimal('25')), c.Etiny(), c.Etop())
    print(sorted(k.__name__ for k, v in c.flags.items() if v))


root = Decimal(value='2').sqrt
near = Decimal('12.345').remainder_near
with localcontext(prec=4) as active:
    print(root(), root(context=c), near(other=3, context=active))
    active.prec = 8
    print(root(), near(3), near(3, c))

# Reuse reduced exponential intervals for both signs and change traps in place.
c = Context(prec=12)
for rate in ('0.125', '0.05', '-0.125', '-0.05', '0.125'):
    c.clear_flags()
    factor = c.exp(Decimal(rate))
    print(factor, c.ln(factor), c.flags[Inexact])
c.clear_flags()
c.traps[Inexact] = True
try:
    c.exp(Decimal('0.125'))
except Inexact:
    print(c.flags[Inexact])

c = Context()
c.clear_traps()
for precision in (1, 4, 70):
    c.prec = precision
    for text in ('0', '1', '10110', '20001', '-0', '1.0', '1E-101', '1E+123'):
        x = Decimal(text)
        c.clear_flags()
        print(c.logical_invert(x), c.logical_xor(x, 101), c.logb(x))
        print(sorted(k.__name__ for k, v in c.flags.items() if v))

# Carry into the next decade at and below Emax, with and without clamping.
for limit in (0, 1, 2):
    c = Context(prec=3, Emin=-2, Emax=limit, clamp=1)
    c.clear_traps()
    for text in ('2.30258', '4.60517', '-0.0001', '-4.60518', '-9.9'):
        c.clear_flags()
        print(c.exp(Decimal(text)), sorted(k.__name__ for k, v in c.flags.items() if v))

# Descriptor and bound calls share keyword binding, including reordered keys.
x = Decimal('2.75')
y = Decimal('1.50')
c = Context(prec=4)
print(Decimal.sqrt(x, context=c), x.sqrt(context=c), Decimal.sqrt(x, c))
print(x.remainder_near(context=c, other=y), Decimal.remainder_near(x, y, context=c))
for call in (lambda: x.sqrt(c, context=c), lambda: x.sqrt(unexpected=c),
             lambda: Decimal.remainder_near(x, y, other=y)):
    try:
        call()
    except TypeError as error:
        print(type(error).__name__)

# Neighbours at the largest finite value, zero and the smallest subnormal.
for precision in (1, 3, 15, 16, 38):
    c = Context(prec=precision, Emin=-2, Emax=2, clamp=1)
    c.clear_traps()
    for text in ('999', '-999', '1E-4', '-1E-4', '1.000', '0.99999', '1E+3', '-1E+3'):
        x = Decimal(text)
        c.clear_flags()
        print(c.next_plus(x), c.next_minus(x), any(c.flags.values()))
    for text in ('2.25', '2.25000000000000000000000000001', '0.00009999999999999999',
                 '999999.999999999999999999999999', '1E-80', '123456789123456789123456789123456789'):
        c.clear_flags()
        print(c.sqrt(Decimal(text)), sorted(k.__name__ for k, v in c.flags.items() if v))

from decimal import Rounded, Underflow, Overflow, DecimalException
c = Context(prec=3, Emin=-2, Emax=2, traps=[Rounded, Inexact, Underflow, Overflow])
for text in ('1', '-99', '99'):
    c.clear_flags()
    try:
        c.exp(Decimal(text))
    except DecimalException as error:
        print(type(error).__name__, sorted(k.__name__ for k, v in c.flags.items() if v))

# On either side of the logarithm reduction threshold and a power of two.
for precision in (1, 8, 34, 68):
    c = Context(prec=precision)
    for text in ('0.13999999999999999999', '1.4', '1.40000000000000000001',
                 '2.79999', '2.80001', '5.6', '7.99999999999999999999', '8.00001'):
        x = Decimal(text)
        print(c.ln(x), c.log10(x), c.exp(x))

for text in ('-0.00', '1E+20', 'Infinity', 'NaN42'):
    x = Decimal(text)
    print(type(x).__name__, x.real is x, x.imag, x.imag.imag, Decimal.imag.__get__(x))
    with localcontext(capitals=0):
        print(x, str(x), repr(x))
    print(x, str(x), repr(x))

class DecimalSink:
    def write(self, text):
        print(repr(text))

print(Decimal('1.20'), Decimal('-0'), Decimal('1E+8'), sep='/', end='!', file=DecimalSink())
print('total', Decimal('1.20'), Decimal('NaN'), sep=' / ')

# The live signal view preserves order and observes later writes.
c = Context()
view = c.flags.items()
for key, value in view:
    if key is Inexact:
        c.flags[Rounded] = True
    print(key.__name__, value)
c.clear_flags()
print([(key.__name__, value) for key, value in view])
print([(key.__name__, value) for key, value in c.traps.items()])
it = iter(view)
print(next(it)[0].__name__)
c.flags[Inexact] = True
print([(key.__name__, value) for key, value in it])
view2 = c.flags.items()
print(view is view2, len(view2), (Inexact, True) in view2)
c.clear_flags()
print(len(view), (Inexact, False) in view, (Inexact, True) in view2)

# Exact squares keep trailing zeros. Irrational roots can round across a decade.
for precision in (1, 3, 8, 20):
    c = Context(prec=precision, Emin=-3, Emax=3, clamp=1, rounding='ROUND_DOWN')
    c.clear_traps()
    for text in ('2.2500', '0.0250', '9.99999E+1', '9.99999E+7', '1.01E-8',
                 '2.24999999999999999', '2.25000000000000001', '9007199254740991'):
        c.clear_flags()
        print(precision, text, c.sqrt(Decimal(text)), sorted(k.__name__ for k, v in c.flags.items() if v))

for precision in (1, 4, 12):
    c = Context(prec=precision)
    for text in ('-0.00', '1E-9', '-10.00', '12345678901234567890'):
        x = Decimal(text)
        for shift in (-precision, -1, 0, 1, precision):
            print(c.rotate(x, shift), c.shift(x, shift))

# Calls through the class still validate the receiver. Bound methods keep
# the original context and see changes made after extraction.
c = Context(prec=3)
r = c.sqrt
v = Decimal('2')
print(c.sqrt(v), Decimal.sqrt(v, c), r(v))
c.prec = 7
print(c.sqrt(v), Decimal.sqrt(v, context=c), r(v))
try:
    Decimal.sqrt(2)
except TypeError as error:
    print(error)

# Python exposes an actual generator to users of iter(SignalDict.items()).
view = c.flags.items()
it = iter(view)
print(type(it).__name__, iter(it) is it, next(it)[0].__name__)
print(it.send(None)[0].__name__)
it.close()
print(next(it, 'done'), len(list(view)))
it = iter(view)
print(it.gi_running, it.gi_suspended, it.gi_yieldfrom)
try:
    it.send(1)
except TypeError as error:
    print(error)
print(it.send(None)[0].__name__, it.gi_suspended)
it.close()
print(it.gi_suspended, next(it, None))

c.clear_flags()
kept = list(view)
for key, value in view:
    print(key.__name__, value)
    c.flags[kept[-1][0]] = True
print([value for key, value in kept], [value for key, value in view])

# Validate discarded digits too. Leading zero extension and truncation cross
# both machine-word and multiple-precision boundaries.
for width in (1, 31, 32, 53, 64, 65, 129, 513):
    c = Context(prec=width)
    c.clear_traps()
    a = Decimal('101100' * 100)
    for b in (Decimal('0'), Decimal('1'), Decimal('110' * 55), Decimal('2' + '0' * 600)):
        c.clear_flags()
        print(width, c.logical_and(a, b), c.logical_or(a, b), c.logical_xor(a, b))
        print(sorted(k.__name__ for k, v in c.flags.items() if v))

# The real component is the original object, including for nonfinite values.
for v in (Decimal('-0.00'), Decimal('NaN3'), Decimal('-Infinity'), c.sqrt(Decimal(2))):
    print(v.real is v, v.real.real is v, Decimal.real.__get__(v, Decimal) is v)
    try:
        v.real = Decimal(0)
    except AttributeError:
        print('read-only')

# A very long discarded tail can move a root across a half-even midpoint.
# Trailing zero pairs on an exact square affect Rounded but not Inexact.
for precision in (1, 2, 7, 14, 15, 28):
    c = Context(prec=precision, Emin=-8, Emax=8, rounding='ROUND_UP')
    c.clear_traps()
    for digit in (0, 2, 3, 9):
        root = (10**precision + 10 * digit + 5) * 10**120
        for change in (-1, 0, 1):
            for exponent in (-260, -242, -241):
                v = Decimal(str(root * root + change) + 'E' + str(exponent))
                c.clear_flags()
                print(c.sqrt(v), sorted(k.__name__ for k, v in c.flags.items() if v))
    for value in ('4.' + '0' * 480, '2.' + '0' * 480, '0.' + '9' * 480):
        c.clear_flags()
        print(c.sqrt(Decimal(value)), sorted(k.__name__ for k, v in c.flags.items() if v))

# Direct, extracted, and class descriptors must validate arguments alike.
c = Context(prec=4)
v = Decimal(2)
for method in (c.sqrt, c.next_plus, c.shift, c.compare):
    try:
        method()
    except TypeError as error:
        print(error)
    try:
        method(v, v, v)
    except TypeError as error:
        print(error)
    try:
        method(a=v)
    except TypeError as error:
        print(error)
try:
    c.sqrt(v, v)
except TypeError as error:
    print(error)
try:
    Decimal.shift(v, 1, context=0)
except TypeError as error:
    print(error)
try:
    v.sqrt(context='wrong')
except TypeError as error:
    print(error)
print(Decimal.shift(v, other=1, context=c), v.shift(other=1, context=c))

# Truncating a mantissa to the working precision must enclose every suffix.
# Exercise both orders of reuse of the same short and long prefix.
for precision in (2, 9, 28):
    c = Context(prec=precision, Emin=-5, Emax=5, clamp=1)
    c.clear_traps()
    for prefix in ('1.23456789012345678901234567890123456789', '1.99999', '2.00001', '0.99', '9.99999'):
        head = prefix[:precision + 9].ljust(precision + 9, '0')
        for text in (head, head + '0' * 900 + '1', head + '9' * 901, head):
            x = Decimal(text)
            c.clear_flags()
            print(c.ln(x), c.log10(x), c.exp(x), c.exp(Decimal('-' + text)),
                  sorted(k.__name__ for k, v in c.flags.items() if v))

# Round long tails without losing exact-zero suffixes, half ties or carries.
for mode in ('ROUND_CEILING', 'ROUND_DOWN', 'ROUND_FLOOR', 'ROUND_HALF_DOWN',
             'ROUND_HALF_EVEN', 'ROUND_HALF_UP', 'ROUND_UP', 'ROUND_05UP'):
    c = Context(prec=3, Emin=-4, Emax=4, rounding=mode)
    c.clear_traps()
    for prefix in ('120', '-125', '999', '-998'):
        for guard in ('0', '4', '5', '9'):
            for last in ('0', '1'):
                x = Decimal(prefix + '.' + guard + '0' * 400 + last)
                c.clear_flags()
                print(c.plus(x), c.quantize(x, Decimal('1')),
                      sorted(k.__name__ for k, v in c.flags.items() if v))
    for text in ('1E-1000', '-1E-1000', '5E-7', '-5.000000000001E-7', '0E-1000'):
        c.clear_flags()
        print(c.plus(Decimal(text)), sorted(k.__name__ for k, v in c.flags.items() if v))

# Neighbours use directed spacing regardless of rounding mode. An exact
# trailing-zero suffix and a nonzero suffix differ on the inward step.
for precision in (1, 3, 9, 30):
    for clamp in (0, 1):
        c = Context(prec=precision, Emin=-3, Emax=3, clamp=clamp, rounding='ROUND_UP')
        c.clear_traps()
        for sign in ('', '-'):
            for text in ('1.' + '0' * 300, '1.' + '0' * 300 + '1', '9.' + '9' * 300 + 'E3',
                         '1E+40', '1E-400', '1.0001E-3', '9.99999E-4', '0.00010000'):
                x = Decimal(sign + text)
                c.clear_flags()
                print(c.next_minus(x), c.next_plus(x), any(c.flags.values()))
                print(c.next_toward(x, Decimal(0)), sorted(k.__name__ for k, v in c.flags.items() if v))

# Quantize signals Subnormal on the rounded result, never Underflow. Clamp
# and carry must be resolved before reporting flags or raising a trap.
from decimal import Subnormal, Clamped, InvalidOperation
for clamp in (0, 1):
    c = Context(prec=3, Emin=-2, Emax=2, clamp=clamp)
    c.clear_traps()
    for value, target in (('1E-4', '1E-4'), ('1.5E-4', '1E-4'), ('1.0E-4', '1E-4'),
                          ('1E-6', '1E-4'), ('0.00999', '1E-4'), ('-0E+1', '1E+2'),
                          ('123', '1E+1'), ('999.5', '1E+2'), ('1000', '1E+1'),
                          ('Infinity', '-Infinity'), ('1', 'NaN42'), ('sNaN3', '1')):
        x, y = Decimal(value), Decimal(target)
        c.clear_flags()
        print(c.quantize(x, y), x.quantize(y, context=c), sorted(k.__name__ for k, v in c.flags.items() if v))
    for value, target in (('1.5E-4', '1E-4'), ('123', '1E+1')):
        c.clear_flags()
        c.traps[Inexact] = c.traps[Subnormal] = c.traps[Clamped] = True
        try:
            c.quantize(Decimal(value), Decimal(target))
        except DecimalException as error:
            print(type(error).__name__, sorted(k.__name__ for k, v in c.flags.items() if v))

# Shared numeric text decoding handles ASCII, mixed digit blocks, supplementary
# digits and the different underscore rules of Decimal versus int and float.
for text in ('  -001_235  ', '٣٤٥', '１２３', '१٢3４', '𝟙𝟚𝟛𝟜', '𝟖𝟡𝟢', '٣_٤_٥',
             '  +٣.٤٥e-٢ ', '1__2', '_1_', '1_2_', '  -0.00 ', '9e+3', '1_2.3_4'):
    print(Decimal(text))
    for convert in (int, float):
        try:
            print(convert(text))
        except ValueError as error:
            print(type(error).__name__)

# Logical input validation survives precision changes. Invalid digits above
# the precision must still signal after the flag is cleared or traps change.
a = Decimal('101001' * 40)
b = Decimal('1100101' * 32)
bad = Decimal('2' + '0' * 290 + '1')
for precision in (2, 241, 1, 50, 257):
    c = Context(prec=precision)
    c.clear_traps()
    print(c.logical_or(a, b), c.logical_xor(a, b), c.logical_and(a, b), c.logical_invert(a))
    print(c.logical_and(bad, a), any(c.flags.values()))
    c.clear_flags()
    print(c.logical_invert(bad), any(c.flags.values()))
    c.traps[InvalidOperation] = True
    try:
        c.logical_xor(a, bad)
    except DecimalException as error:
        print(type(error).__name__)

# An unscaled integer square root must preserve the preferred exponent, including
# trailing zeros. Adjacent nonsquares still require a full precision result.
for digits in (16, 31, 87):
    root = 10**digits - 123
    for offset in (0, 1, -1):
        for exponent in ('E-20', '00E-22', '0E-21'):
            x = Decimal(str(root * root + offset) + exponent)
            for precision in (digits, 2 * digits, 4 * digits):
                c = Context(prec=precision)
                print(c.sqrt(x), sorted(k.__name__ for k, v in c.flags.items() if v))

# Canonical digits survive repeated signed, fixed and engineering formatting.
for text in ('000', '-000.000', '+.0012000', '-000012.3400', '00010E-8',
             '000.00123E+30', '-NaN0120', '-Infinity', '9' * 96 + '.500'):
    x = Decimal(text)
    for capitals in (0, 1):
        with localcontext(capitals=capitals) as c:
            c.clear_flags()
            print(x, x.to_eng_string(), format(x, 'f'), format(x, '+.4g'),
                  format(x, '.3E'), format(x, '.14e'), format(x, 'e'), x, any(c.flags.values()))

# A sticky flag still raises when a trap is enabled after the first operation.
c = Context(prec=3, Emin=-2, Emax=2)
for text in ('2', '1E-20', '1E+20', '-1'):
    c.clear_flags()
    c.clear_traps()
    x = Decimal(text)
    print(c.sqrt(x))
    for trap in (Rounded, Inexact, Underflow, Overflow, InvalidOperation):
        c.traps[trap] = True
        try:
            print(c.sqrt(x))
        except DecimalException as error:
            print(type(error).__name__, sorted(k.__name__ for k, v in c.flags.items() if v))
