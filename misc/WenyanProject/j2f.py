from opencc import OpenCC
cc_s2t = OpenCC('s2t')
while True:
    x = input()
    if x == 'q':
        break
    print(cc_s2t.convert(x))
