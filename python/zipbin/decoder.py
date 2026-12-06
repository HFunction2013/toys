from base64 import b85decode
import sys
with open(sys.argv[1] + ".bin", "r") as fp:
	x = fp.readline()
x = eval(x)
with open(sys.argv[1], "wb") as fp:
	fp.write(b85decode(x))