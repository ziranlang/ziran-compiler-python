"""No imports are needed to trigger implicit index conversion."""
class One:
    __index__ = lambda self: True


one = One()
print(int(one))
print(['zero', 'one'][one])
print('ab'[one])
print(One.__index__(one), int(True))
