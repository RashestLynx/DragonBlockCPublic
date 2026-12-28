"""Puts back what the other extractors do not know: where missions take place, the Saibaman side quest, and every text added by hand.
Run it last, after extract_story.py. Usage: python tools/extract_extra.py"""
import json
R='src/main/resources/'; X=json.load(open('tools/extra.json',encoding='utf-8')); P=R+'dbcport/story.json'; s=json.load(open(P,encoding='utf-8'))
s=[c for c in s if c['id']!=X['saga']['id']]+[X['saga']]
for c in s:
    for m in c['missions']:
        if m['id'] in X['at']: m['at']=X['at'][m['id']]
json.dump(s,open(P,'w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=1)
P=R+'assets/dbcport/lang/en_us.json'; L=json.load(open(P,encoding='utf-8')); n=len(L)
for k,v in X['lang'].items(): L.setdefault(k,v)
json.dump(L,open(P,'w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=1); print(len(X['at']),'places,',len(L)-n,'texts put back')
