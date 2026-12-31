"""Index deprecations obey the same registry as explicit Python warnings."""
import _opcode
import warnings


class Index:
    def __index__(self):
        return True


with warnings.catch_warnings(record=True) as records:
    warnings.simplefilter('always')
    for _ in range(2):
        print(_opcode.is_valid(Index()))
    warnings.simplefilter('ignore', DeprecationWarning)
    print(_opcode.is_valid(Index()))
    print([(w.category.__name__, w.lineno, str(w.message)) for w in records])
    warnings.simplefilter('error', DeprecationWarning)
    try:
        _opcode.has_arg(Index())
    except DeprecationWarning as error:
        print(type(error).__name__, error)

with warnings.catch_warnings(record=True) as records:
    warnings.simplefilter('always')
    index = Index()
    print(int(index), int(True), index.__index__())
    print('ab'[index], [1, 2][index])
    print([(w.category.__name__, w.lineno, str(w.message)) for w in records])
