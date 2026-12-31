import pickle
import pickletools

for proto in range(6):
    values = [0, 255, 256, 65535, 65536, -1, True, None, 2**70, -2**70, 'x']
    packet = pickle.dumps(values, proto)
    print(packet, pickle.loads(packet) == values)
    print([(op.name, arg, pos) for op, arg, pos in pickletools.genops(packet)])
for packet in (b'K', b'M', b'M\x01', b'K\x02M\x01\x02.'):
    try:
        print([(op.name, arg, pos) for op, arg, pos in pickletools.genops(packet)])
    except ValueError as error:
        print(error)

for bits in (31, 32, 39, 40, 63, 64, 95, 96, 127, 128, 2039, 2040, 2047, 2048):
    n = 1 << bits
    for x in (n - 1, n, -n, -n - 1):
        data = pickle.dumps(x, 4)
        print(len(data), data[:18], data[-7:], pickle.loads(data) == x)

# A telemetry record with signed readings, a shared calibration and raw data.
calibration = [0, 255, 256, 65535, 65536, -2147483648, 2147483647, -1]
readings = calibration * 160 + [b'raw', None, False] + calibration
record = [calibration, readings, calibration]
for proto in (1, 2, 4, 5):
    data = pickle.dumps(record, proto)
    decoded = pickle.loads(data)
    print(len(data), decoded == record, decoded[0] is decoded[2])
    print([(op.name, pos) for op, arg, pos in pickletools.genops(data)
           if op.name in ('BINGET', 'APPENDS', 'STOP')])

for data in (b'J\x00\x00\x00\x80.', b'r\xff\xff\xff\xff.', b'J\x00\x00\x00'):
    try:
        print([(op.name, arg, pos) for op, arg, pos in pickletools.genops(data)])
    except ValueError as error:
        print(error)

# Check cursor synchronization after switching between fixed and variable fields.
from io import BytesIO
mixed = b'K\x01X\x03\x00\x00\x00abcM\x00\x02I-123\n.K\x05.'
stream = BytesIO(mixed)
for source in (mixed, stream, stream):
    print([(op.name, value, pos) for op, value, pos in pickletools.genops(source)])
print(stream.tell())

# Signed six-byte LONG1 values and unsigned frame lengths use different signs.
for bits in (39, 40, 46, 47, 48, 49):
    for value in (-(2**bits)-1, -(2**bits), 2**bits-1, 2**bits):
        packet = pickle.dumps(value, 5)
        print(pickle.loads(packet), [(op.name, n) for op, n, pos in pickletools.genops(packet)])

# Breaking out of a loop must leave the generator ready at the next record.
ops = pickletools.genops(b'K\x03M\x01\x04.')
for op, value, pos in ops:
    print(op.name, value, pos)
    break
print(next(ops)[1:])
print([op.name for op, value, pos in ops])
print(next(ops, None))

# Nonuniform words catch byte-order and sign errors across chunk boundaries.
for value in (0x0123456789abcdef0123456789abcdef, -0xffeeddccbbaa99887766554433221100):
    packet = pickle.dumps(value, 5)
    print(packet, pickle.loads(packet))

# A valid prefix must be yielded before the error on a partial next field.
ops = pickletools.genops(b'M\x01\x00M\x02\x00M\x03')
print(next(ops)[1:], next(ops)[1:])
try:
    next(ops)
except ValueError as error:
    print(error)

# Immediate iteration must still produce distinct, retainable opcode tuples.
read_ops = pickletools.genops
saved = [row for row in read_ops(b'K\x01K\x02.')]
print([(op.name, arg, pos) for op, arg, pos in saved], saved[0] is saved[1])
source = BytesIO(b'K\x01K\x02.')
for row in read_ops(source):
    print(row[0].name, source.tell())
    break
print([(op.name, arg, pos) for op, arg, pos in read_ops(source)])
read_ops = lambda source: [('custom', source, 1)]
print([row for row in read_ops('rebound')])

# Creating and rejecting a first send must not consume any stream data.
source = BytesIO(b'K\x01K\x02.')
ops = pickletools.genops(source)
print(type(ops).__name__, ops.gi_running, ops.gi_suspended, ops.gi_yieldfrom)
try:
    ops.send(1)
except TypeError as error:
    print(error, source.tell())
print(ops.send(None)[1:], ops.gi_suspended, source.tell())
try:
    ops.throw(ValueError('cancel'))
except ValueError as error:
    print(error, ops.gi_suspended, next(ops, None), source.tell())

# Each flat loop owns its decoder, including nested and suspended iterations.
read_ops = pickletools.genops
packet = b'K\x03M\x04\x01.'
print([(x, y, i, j) for a, x, i in read_ops(packet) for b, y, j in read_ops(packet)])
g = ((op.name, arg, pos) for op, arg, pos in read_ops(packet))
print(next(g), list(g))
try:
    for x, y in read_ops(packet):
        pass
except ValueError as error:
    print(error)

source = BytesIO(b'K\x01K\x02K\x03.')
ops = read_ops(source)
print(next(ops)[1:])
source.seek(4)
print(next(ops)[1:], next(ops)[1:])


class ForwardOnly:
    def __init__(self, data):
        self.stream = BytesIO(data)

    def read(self, size):
        return self.stream.read(size)


ops = read_ops(ForwardOnly(b'K\x01?'))
print(next(ops)[1:])
try:
    next(ops)
except ValueError as error:
    print(error)

# MARK owns only the values above it. POP and POP_MARK restore the outer stack.
for packet in (b'K\x01(0.', b'K\x02(K\x031.', b'((K\x01l(K\x02tt.',
               b'](K\x01(K\x02K\x03te.', b'(K\x04(K\x05ld.'):
    print(pickle.loads(packet))
recursive = []
recursive.extend([recursive, (recursive,), [recursive]])
for proto in range(6):
    value = pickle.loads(pickle.dumps(recursive, proto))
    print(value[0] is value, value[1][0] is value, value[2][0] is value)

for packet in (b'(.', b'(2.', b'K\x01(\x85.', b'1.', b't.', b'0.'):
    try:
        pickle.loads(packet)
    except pickle.UnpicklingError as error:
        print(packet, str(error))

# Signed lengths, empty coefficients and truncated LONG fields at nonzero offsets.
for packet in (b'\x8b\xff\xff\xff\xff.', b'\x8b\x03\0\0\0\1', b'\x8a\x03\x02', b'\x8b\x01\0'):
    try:
        pickle.loads(packet)
    except pickle.UnpicklingError as error:
        print(error)
    try:
        list(read_ops(packet))
    except ValueError as error:
        print(error)
for size in (0, 1, 5, 6, 7, 11, 12, 13, 17, 18, 19, 255):
    packet = b'\x80\x04\x8a' + bytes([size]) + b'\xff' * size + b'.'
    print(pickle.loads(packet), pickle.load(BytesIO(packet)), list(read_ops(packet))[1][1:])

# Hash iterators discover exhaustion after starting the next batch.
for size in (0, 1, 999, 1000, 1001, 2000):
    for container in ({i: i for i in range(size)}, set(range(size))):
        packet = pickle.dumps(container, 5)
        print(size, len(packet), pickle.loads(packet) == container,
              [(op.name, pos) for op, arg, pos in read_ops(packet)
               if op.name in ('MARK', 'SETITEM', 'SETITEMS', 'ADDITEMS')])


def changing(item):
    if item == 1:
        if mode == 'grow':
            values.append(4)
        elif mode == 'shrink':
            values.pop()
        elif mode == 'dict':
            values[3] = 0
        else:
            values.add(3)


for mode, values in [('grow', [1, 2, 3]), ('shrink', [1, 2, 3]), ('dict', {1: 0, 2: 0}), ('set', {1, 2})]:
    stream = BytesIO()
    writer = pickle.Pickler(stream, 5)
    writer.persistent_id = changing
    try:
        writer.dump(values)
        print(mode, pickle.loads(stream.getvalue()))
    except RuntimeError as error:
        print(mode, error)

# Mixed-width integer chunks may end at a frame boundary or a noninteger.
words = [-2147483648, -1, 0, 1, 255, 256, 65535, 65536, 2147483647]
for protocol in (1, 2, 4, 5):
    for size in (15, 16, 17, 255):
        values = (words * 30)[:size] + [True, -0.0, 1.5, 2**31, -(2**31)-1, None]
        packet = pickle.dumps(values, protocol)
        print(packet, pickle.loads(packet) == values)
for size in (65520, 65525, 65530):
    values = [b'a' * size, words * 7]
    packet = pickle.dumps(values, 5)
    print(len(packet), pickle.loads(packet) == values, packet[-280:],
          [(arg, pos) for op, arg, pos in read_ops(packet) if op.name == 'FRAME'])

# EXT and memo opcodes share widths, but EXT4 is signed. Every truncated
# argument must report the same error for a bytes object and a stream.
for opcode, width in ((130, 1), (131, 2), (132, 4), (106, 4), (114, 4)):
    for n in range(width + 1):
        packet = bytes([opcode]) + b'\xff' * n
        if n == width:
            packet += b'.K\x01.'
        for source in (packet, BytesIO(packet)):
            try:
                print([(op.name, arg, pos) for op, arg, pos in read_ops(source)])
            except ValueError as error:
                print(error)

# None and booleans need no memo entries. Protocol 1 keeps text booleans.
for proto in (1, 2, 4, 5):
    for first in (None, True, False, 1):
        values = [first] + [None, 255, True, -1000, False, 65535, 0] * 5 + [-0.0, b'end']
        wire = pickle.dumps(values, proto)
        print(wire, pickle.loads(wire))
for pad in (65520, 65524, 65529):
    values = [b'x' * pad, [None, True, 255, -1, False] * 12]
    wire = pickle.dumps(values, 5)
    print(len(wire), wire[-150:], pickle.loads(wire)[1],
          [(arg, pos) for op, arg, pos in read_ops(wire) if op.name == 'FRAME'])

# Signed LONG records cross both the wide conversion and LONG4 boundaries.
for bits in (1014, 1015, 1016, 1019, 1023, 1024, 2039, 2040, 2041, 16384):
    for sign in (1, -1):
        for tail in (-1, 0, 0xabcdef9876543210):
            n = sign * ((1 << bits) + tail)
            packet = pickle.dumps(n, 5)
            print(len(packet), packet[:26], packet[-12:], pickle.loads(packet) == n,
                  [v == n for op, v, pos in read_ops(packet) if op.name in ('LONG1', 'LONG4')])
for byte in (b'\x00', b'\xff'):
    data = b'\x8a\x80' + b'\x91' + byte * 127 + b'.'
    print(pickle.loads(data), [(op.name, v, pos) for op, v, pos in read_ops(data)])

# A dense signed payload spans multiple conversion chunks, in both directions.
for high in (b'\x71', b'\xa3'):
    payload = bytes(range(256)) * 33 + high
    packet = b'\x80\x02\x8b\x01\x21\x00\x00' + payload + b'.'
    n = pickle.loads(packet)
    print(n < 0, n % 1000000007, pickle.dumps(n, 2) == packet)

# Inline strings must preserve UTF-8, embedded nulls, sparse memo indexes
# and references on either side of the one-byte memo index boundary.
for protocol in range(1, 6):
    fields = ['', '\x00\x7f', 'x' * 63, 'y' * 64, 'z' * 65, 'café', 'abc雪', '🙂']
    packet = pickle.dumps(fields, protocol)
    print(packet, pickle.loads(packet))
    fields = ['field-' + str(i) for i in range(270)]
    packet = pickle.dumps([fields, fields[253], fields[254], fields[255], fields[-1]], protocol)
    result = pickle.loads(packet)
    print(len(packet), packet[-30:], result[0] == fields,
          [result[i + 1] is result[0][idx] for i, idx in enumerate((253, 254, 255, -1))])
for packet in (b'\x8c\x03abcq\xffh\xff.', b'X\x03\0\0\0abcr\x00\x01\0\0j\x00\x01\0\0.',
               b'\x8c\x03ab', b'X\x03\0\0', b'\x8c\x01ar\x00\x01', b'\x94.'):
    try:
        print(pickle.loads(packet))
    except pickle.UnpicklingError as error:
        print(error)

# Compare standalone integers with the recursive writer and file API.
for proto in (None, -1, 0, 1, 2, 3, 4, 5):
    for value in (0, 255, 256, 65535, 65536, -2147483648, -2147483649,
                  2147483647, 2147483648, -(1 << 127), 1 << 127, 1 << 2040,
                  False, None, -0.0):
        wire = pickle.dumps(value, proto)
        file = BytesIO()
        pickle.Pickler(file, proto).dump(value)
        print(proto, len(wire), wire[:24], wire[-6:], wire == file.getvalue(),
              pickle.loads(wire + b'trailing') == value,
              pickle.loads(pickle.dumps([value], protocol=proto)) == [value])

# A GET at the start of a MARK can refer to the list currently being built.
for packet in (b']q\x00(h\x00h\x00e.', b']r\x00\x01\0\0(j\x00\x01\0\0j\x00\x01\0\0e.'):
    cycle = pickle.loads(packet)
    print(len(cycle), cycle[0] is cycle, cycle[1] is cycle)
for packet in (b'Nh\x04.', b'Nj\x00\x01\0\0.', b'Nj\x01\x02', b'Nh', b'Nq\x00h\x00.'):
    try:
        print(pickle.loads(packet))
    except pickle.UnpicklingError as error:
        print(error)

# Scalar runs can resume after a nested object, a long integer, or a frame.
for protocol in (1, 2, 4, 5):
    shared = [77]
    row = [shared] + [None, 256, True, -1] * 10 + [2**80, -0.0] + [65535] * 65
    for container in (list, tuple):
        values = container(row * 11 + [shared])
        packet = pickle.dumps(values, protocol)
        decoded = pickle.loads(packet)
        print(len(packet), packet[:24], packet[-24:], decoded == values,
              decoded[0] is decoded[-1], pickle.dumps(decoded, protocol) == packet)
for pad in (65410, 65487, 65520):
    values = (b'a' * pad,) + tuple([256, None, -1, True, 1] * 80)
    packet = pickle.dumps(values, 5)
    print(len(packet), pickle.loads(packet) == values,
          [(a, pos) for op, a, pos in read_ops(packet) if op.name == 'FRAME'])

# Empty, negative, truncated and complete variable-width scalar fields.
for packet in (b'\x8a\0.', b'\x8b\0\0\0\0.', b'\x8a\x01\x80.', b'\x8b\x01\0\0\0\xff.',
               b'\x8a\x03\x01', b'\x8b\xff\xff\xff\xff.', b'\x8b\x01\0', b'C\x03xy',
               b'C\0.', b'](C\x02xyq\x01\x8a\x01\xffh\x01e.'):
    try:
        print(pickle.loads(packet))
    except pickle.UnpicklingError as error:
        print(error)
packet = bytearray(b'C\x03abc.')
value = pickle.loads(packet)
packet[2] = 90
print(value, pickle.loads(packet))

# Dense memo entries may be overwritten or followed by sparse explicit PUTs.
# MEMOIZE counts entries, including when that index is already occupied.
for packet in (b'(Nq\0K\x07q\0h\0K\x08\x94h\x01t.',
               b'(N\x94K\x02q\x06K\x03\x94h\0h\x06h\x02t.',
               b'(K\x01q\x01K\x04\x94h\x01t.',
               b'(Np0\nI12\np3\ng0\ng3\nt.', b'Nq\x04h\x02.'):
    for load in (lambda: pickle.loads(packet), lambda: pickle.load(BytesIO(packet))):
        try:
            print(load())
        except pickle.UnpicklingError as error:
            print(error)
shared = []
shared.append(shared)
packet = pickle.dumps([shared, shared], 5)
first = pickle.loads(packet)
first[0].append(8)
for i in range(4):
    other = pickle.loads(packet)
    print(len(other[0]), other[0] is other[1], other[0][0] is other[0], other[0] is first[0])

# A scalar can end before trailing bytes or continue into another operation.
# Reading the same bytearray after mutation must use its new value.
for payload in (b'N.', b'\x88.', b'\x89.', b'K\xff.', b'M\xff\xff.',
                b'J\0\0\0\x80.', b'\x8a\0.', b'\x8b\x01\0\0\0\xff.', b'K\x01K\x02\x86.'):
    framed = b'\x80\x05\x95' + bytes([len(payload)]) + b'\0' * 7 + payload
    for packet in (payload, framed, framed + b'K\x03.', framed[:-1], b'\x80\x06' + payload):
        try:
            print(pickle.loads(packet))
        except (ValueError, pickle.UnpicklingError, EOFError) as error:
            print(type(error).__name__, error)
packet = bytearray(b'K\0.')
for n in (0, 1, 128, 255):
    packet[1] = n
    print(pickle.loads(packet))
