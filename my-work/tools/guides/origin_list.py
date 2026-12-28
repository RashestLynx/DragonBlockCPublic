"""python guides/origin_list.py FOLDER...   the files in which nothing of the original was found"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import origin as O,glob
S=O.theirs()
for d in sys.argv[1:]:
    n=[]; t=0
    for f in sorted(glob.glob(d+'/**/*',recursive=True)):
        if os.path.isfile(f): t+=1; (O.look(f,*S) or n.append(os.path.relpath(f,d).replace('\\','/')))
    print('==',d,len(n),'of',t); print(' '.join(n)[:3500])
