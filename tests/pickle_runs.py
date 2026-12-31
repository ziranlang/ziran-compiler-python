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
