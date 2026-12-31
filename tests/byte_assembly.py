import struct


parts = [b'a', bytearray(b'bc'), memoryview(b'\x00de')[1:], b'', b'\xff']
for sep in (b'', b'|', b'\x00\xff', bytearray(b'--')):
    print(sep.join(parts), sep.join(iter(parts)), sep.join(()), sep.join([b'']))
    print(sep.join((b'', b'', b'end', b'')))
print(type(parts[1]).__name__, type(parts[2]).__name__)
parts[1][0] = 90
print(b''.join(parts))
for a in (b'', b'\xff', b'long', bytearray(b'x')):
    for b in (b'', b'\x00', bytearray(b'yz'), memoryview(b'ab')):
        print(a + b)


def items():
    yield b'a'
    yield bytearray(b'b')
    yield 7
    print('iteration completed')


try:
    b''.join(items())
except TypeError as exc:
    print(str(exc))
for count in (0, 1, 2, 257):
    data = b''.join(b'i' + struct.pack('<i', i - 120) for i in range(count))
    print(len(data), data[:6], data[-6:])
