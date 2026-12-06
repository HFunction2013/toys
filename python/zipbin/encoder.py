from base64 import b85encode
import sys
with open(sys.argv[1], "rb") as fp:
    we = fp.read()
with open(sys.argv[1] + ".bin", "w") as fp:
    fp.write(str(b85encode(we)))
 