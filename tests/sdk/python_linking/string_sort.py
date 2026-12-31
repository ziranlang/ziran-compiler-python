"""Sort strings by code point, including values where UTF-16 order differs."""
words = ['\U00010000', '\uffff', '\udfff', 'a\0b', 'a', 'a\0', '', 'a', '\ud800', '\ue000']
for reverse in (False, True):
    print(ascii(sorted(words, reverse=reverse)))
    items = words.copy()
    print(items.sort(reverse=reverse), ascii(items))
    print(sorted(['aa', 'Ab', 'AA', 'ab'], key=str.lower, reverse=reverse))
