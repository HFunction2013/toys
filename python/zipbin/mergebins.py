import sys
whole_dat = ""
for i in range(1, len(sys.argv)):
	with open(sys.argv[i], "r") as fp:
		data = fp.read()
		whole_dat += sys.argv[i]
		whole_dat += '\n' 
		whole_dat += data
		whole_dat += '\n'
with open("merge.bins", "w") as fp:
	fp.write(whole_dat)