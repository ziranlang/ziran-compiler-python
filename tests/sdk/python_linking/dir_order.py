"""Fresh property names and custom __dir__ results use Python ordering."""
class Names:
    pass


obj = Names()
for key in ['prefix_z', 'prefix_A', 'prefix_aa']:
    setattr(obj, key, True)
print([key for key in dir(obj) if key.startswith('prefix_')])
for key in ['prefix_\U00010000', 'prefix_\ue000', 'prefix_\uffff']:
    setattr(obj, key, True)
print(ascii([key for key in dir(obj) if key.startswith('prefix_')]))


class Custom:
    def __dir__(self):
        return ['\U00010000', '\ue000', 'a', 'a']


print(ascii(dir(Custom())))
