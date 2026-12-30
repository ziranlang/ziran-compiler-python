#!/usr/bin/env python3
"""Build the Python ZX compiler and compare it with the native SDK compiler."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE.parents[1] / 'tools'))
import bootstrap

ROOT = bootstrap.ROOT
HOST = bootstrap.HOST
ENV = dict(os.environ, ZIRAN_ROOT=str(ROOT))


def run(*command, env=ENV, success=True):
    result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, timeout=120)
    assert (result.returncode == 0) == success, (result.returncode, result.stderr[-1000:])
    return result.stdout if success else result.stderr


def compare(work, compiler, source):
    expected = run('python3', '-S', source)
    images = []
    for name, command in [('host', [HOST]), ('portable', compiler)]:
        image = work / f'{source.stem}-{name}.zx'
        run(*command, 'build', source, '--target', 'zx', '-o', image)
        run(bootstrap.READER, image)
        assert run(HOST, 'run', image) == expected, (name, source)
        images.append(image.read_bytes())
    assert images[0] == images[1], f'compiled bytes differ for {source}'
    print(f'PASS {source.name} ({len(images[0])} bytes)', flush=True)


def check(work):
    languages = bootstrap.select(['python'])
    assert languages == {'python', 'typescript'}, languages
    bootstrap.prepare_libraries(languages)
    image = work / 'python.zx'
    run(HOST, 'build', *bootstrap.sources(languages), *bootstrap.portable_options(languages),
        '--target', 'zx', '-o', image)
    run(bootstrap.READER, image)
    compiler = [HOST, 'run', image, '--']
    compare(work, compiler, PACKAGE / 'tests/output.py')
    # Exercise multiple grammar requests, pipes larger than their kernel buffer,
    # and an argument containing shell punctuation. No shell interprets the path.
    (work / 'helper.py').write_text('def scale(n):\n    return lambda x: x * n\n')
    source = work / 'closure-$test.py'
    source.write_text('#' + 'x' * 90000 + '\nfrom helper import scale\n'
                      'triple = scale(3)\nprint([triple(i) for i in range(4)])\n'
                      + 'a = 1\n' * 600)
    compare(work, compiler, source)
    # A check must parse without running the application.
    marker = work / 'ran'
    source.write_text(f'open({str(marker)!r}, "w").close()\n')
    run(*compiler, 'check', source)
    assert not marker.exists()
    source.write_text('def broken(:\n')
    output = work / 'invalid.zx'
    error = run(*compiler, 'build', source, '-o', output, success=False)
    assert b'SyntaxError' in error and not output.exists(), error[-500:]
    error = run(*compiler, 'check', source, env=dict(ENV, PATH=str(work)), success=False)
    assert b'python3 on PATH' in error, error[-500:]
    print('PASS syntax errors and missing interpreter', flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='python-portable-') as directory:
        check(Path(directory))
