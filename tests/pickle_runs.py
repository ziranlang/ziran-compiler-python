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
