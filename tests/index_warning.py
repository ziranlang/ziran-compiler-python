"""Index conversions warn once per source line without importing warnings."""
import _opcode


class Index:
    def __init__(self, value):
        self.value = value

    def __index__(self):
        return self.value


for value in (True, False, True):
    print(_opcode.is_valid(Index(value)))
print(_opcode.has_arg(Index(False)))
print(_opcode.is_valid(Index(1)), _opcode.has_arg(True))

index = Index(True)
print(int(index), int(True), index.__index__())
letters = ['a', 'b']
letter = letters[index]
print(letter, 'ab'[index])
