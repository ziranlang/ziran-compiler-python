from decimal import Context, Decimal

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
