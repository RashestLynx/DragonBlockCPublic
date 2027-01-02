"""Which parts of a character are arms: they hang beside the body well above the legs, and most swing when walking (FighterRenderer.arms)."""
def arms_of(parts):
    top=[(i,q) for i,q in enumerate(parts) if q['p']<0 and abs(q['at'][0])>1.2]
    if not top: return ()
    leg=max(q['at'][1] for i,q in top); up=[(i,q) for i,q in top if q['at'][1]<leg-3]; swing=[x for x in up if 'walk' in x[1]]
    return tuple((i,1 if q['at'][0]>0 else -1) for i,q in (swing or up))

"""Who fights with the moves of moves.py: whoever has two arms and two legs at the sides and is no animal. Gives the parts: arms and legs as [number, side], heads as numbers (side 1 is the left)."""
ANIMALS=('EntityDino','EntitySaber','EntityNamekFrog','Dragon','Porunga','RRMecha','OracleFish','Dinodroid','Hirudegarn','Magetta')
def human(name,parts):
    if name.startswith(ANIMALS): return None
    arms=[list(a) for a in arms_of(parts)]; top=[(i,q) for i,q in enumerate(parts) if q['p']<0 and abs(q['at'][0])>.8]
    if not arms: return None
    low=max(q['at'][1] for i,q in top); legs=[[i,1 if q['at'][0]>0 else -1] for i,q in top if q['at'][1]>low-1.5 and [i,1] not in arms and [i,-1] not in arms]
    if {s for _,s in arms}!={1,-1} or {s for _,s in legs}!={1,-1}: return None
    return {'arms':arms,'legs':legs,'head':[i for i,q in enumerate(parts) if q['p']<0 and 'yaw' in q]}
