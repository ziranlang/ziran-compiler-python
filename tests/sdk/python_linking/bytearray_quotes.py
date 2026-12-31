"""Quote selection and escaping differ between bytes and bytearray."""
for data in (b"'", b'"', b"'\"", b"\\'", b"\x00\x80'\n", b"'\t'", b''):
    for value in (data, bytearray(data)):
        print(value, repr(value), ascii(value), [value])
