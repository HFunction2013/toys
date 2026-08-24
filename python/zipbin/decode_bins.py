decode_bins.py:
from base64 import b85decode
import sys
with open(sys.argv[1], "r") as fp:
	lss = fp.readlines()
for i in range(len(lss)):
	lss[i] = lss[i][:-1]
for i in range(int(len(lss) / 2)):
	with open(lss[2 * i], "bw") as fp:
		fp.write(b85decode(eval(lss[2 * i + 1])))