"""Which parts of a character are arms: they hang beside the body well above the legs, and most swing when walking (FighterRenderer.arms)."""
def arms_of(parts):
    top=[(i,q) for i,q in enumerate(parts) if q['p']<0 and abs(q['at'][0])>1.2]
    if not top: return ()
    leg=max(q['at'][1] for i,q in top); up=[(i,q) for i,q in top if q['at'][1]<leg-3]; swing=[x for x in up if 'walk' in x[1]]
    return tuple((i,1 if q['at'][0]>0 else -1) for i,q in (swing or up))
