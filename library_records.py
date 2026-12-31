"""Generate Python SDK helpers in the order their shared C globals are defined."""
from pathlib import Path

MODULES = Path(__file__).resolve().parents[4] / 'modules'
PYTHON = {
    'python': ('printable', 'floats', 'os', 'builtin_io', 'exceptions', 'exception_registry',
               'awaiting', 'buffers', 'format', 'dictionary', 'edge', 'special_math',
               'json_strings', 'json_errors', 'slices', 'strings', 'string_methods', 'system'),
    'python-pathlib': ('os_path',),
    'python-codecs': ('codecs',),
    'python-struct': ('struct',),
    'python-re': ('re',),
    'python-string': ('formatter',),
    'json': ('reader',),
    'javascript': ('object', 'reflect', 'string-number', 'regexp', 'regexp-pattern',
                   'operands', 'operators', 'parents'),
}
SOURCES = {name: MODULES / package / (name + '.c')
           for package, names in PYTHON.items() for name in names}
COMMON = ('dictionary exception_registry printable floats strings string_methods system '
          'object regexp string-number regexp-pattern operands operators parents')
CODECS = ' codecs exceptions format builtin_io edge'


# A program imports either strings.c or string_methods.c. Exercise the other
# choice first so the main probe still owns all shared records in its layout.
INDEX = "s = 'abc'\nprint(s[1])"
METHOD = "s = ' abc '\nprint(s.strip()[1])"
ALTERNATE = {
    'python': 'import os\n' + INDEX,
    'dictionary': INDEX,
    'buffers': 'print(bytearray([1]))\n' + METHOD,
    'formatted': 'print(bytearray([1]))\nimport json\n' + INDEX,
    'codecs': 'import codecs\n' + INDEX,
    'struct': 'import struct\n' + METHOD,
}


def group(name, probe, units):
    probes = {name + '_text.py': ALTERNATE[name], name + '.py': probe}
    return probes, {name + '-' + unit: SOURCES[unit] for unit in units.split()}


GROUPS = {
    'python': group('python', 'import importlib, math, sys, os, struct\n'
                    'async def wait(x): await x\n'
                    'print(bytearray([1]), [1,2][1:])\n'
                    'print(__import__("json").dumps([1]))',
                    ' '.join(unit for unit in SOURCES if unit not in ('formatter', 're'))),
    'python-dictionary': group('dictionary', 'import math\nprint(math.sqrt(3), [1,2][1:])\n'
                               'class C:\n    def f(self): return 1\nfn = C().f\nprint(fn())',
                               COMMON + ' edge special_math slices reflect'),
    'python-buffers': group('buffers', 'print(bytearray([1]))', COMMON + ' buffers edge slices'),
    'python-format': group('formatted', 'import math, re\nprint("{}".format(1), math.sqrt(3), '
                           're.search("[0-9]+", "x42").group(0))',
                           COMMON + CODECS + ' special_math formatter slices reflect re '
                           'json_strings json_errors reader'),
    'python-codecs': group('codecs', 'import json\nprint(json.dumps([1]))',
                           COMMON + CODECS + ' json_strings json_errors reader reflect slices'),
    'python-struct': group('struct', 'import struct\nprint(struct.pack("i", 1))', COMMON + ' struct edge slices exceptions'),
}
