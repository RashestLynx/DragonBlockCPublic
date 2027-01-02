# The drawn figure faces the opponent, walks and flies backwards, and the moves of moves.py as Bedrock animations. Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.

# Locked on (my wish): while the script holds the camera, the player's own game turns the body as it likes and does not take a direction from the script. So the script sends the direction to the opponent along (dbc:face: 0 none, else yaw+1, and 360 more while flying; dbc:nod: up and down), and the drawn figure is turned from wherever the body stands to there
NOD="query.property('dbc:nod')"
TURN="(math.mod(query.property('dbc:face') - query.body_y_rotation + 1259.0, 360.0) - 180.0)" # nothing remembered from one picture to the next: a smoothed value got stuck on an old direction
TURNS="query.property('dbc:face') > 0 ? %s : 0.0"%TURN

def leanl_(e,turns=TURNS,turn=TURN): z='14.4*math.sin(%s)'%e; return {'rotation':[e,turns,0],'position':['-%s*math.sin(%s)'%(z,turn),'14.4*(1-math.cos(%s))'%e,'%s*math.cos(%s)'%(z,turn)]}
# flying backwards the body leans back a little, sideways it stays upright: how much of the way goes toward the opponent (my wish: move back with body and head still facing the enemy)
WAY="math.clamp((query.position_delta(2)*math.cos(query.property('dbc:face')-1)-query.position_delta(0)*math.sin(query.property('dbc:face')-1))/math.max(math.sqrt(query.position_delta(0)*query.position_delta(0)+query.position_delta(2)*query.position_delta(2)),0.05),-0.5,1)"
# not locked on: the body turns to where the player looks (the game twists it aside when flying sideways or back) and leans the way it really moves
WAYL=WAY.replace("query.property('dbc:face')-1",'query.body_y_rotation+query.target_y_rotation'); assert 'dbc:face' not in WAYL
POSE['fly_lock']={**POSE['fly'],'root':leanl_('(40*%s*%s)'%(GO,WAY)),'head':[NOD,0,0]}
POSE['dash_lock']={**POSE['dash'],'root':leanl_('(80+%s)'%NOD)}
POSE['fly']['root']=leanl_('(40*%s*%s)'%(GO,WAYL),HY,HY); POSE['dash']['root']=leanl_('(80+%s)'%HX,HY,HY)
# on the ground, locked on: stepping back and to the side. A foot is lifted while it swings the way one goes, so the steps really run backwards; sideways the legs open and close
STEP='query.modified_distance_moved*38.17'; MV='math.min(1.0,query.modified_move_speed*1.6)'
def step_(o,sg): return {'rotation':['%d*math.cos(%s+%d)*%s'%(30,STEP,o,MV),0,sg*2],'position':[0,'1.6*math.max(0.0,-math.sin(%s+%d))*%s'%(STEP,o,MV),0]}
def open_(o,sg): return {'rotation':['8*math.cos(%s+%d)*%s'%(STEP,o,MV),0,'%d*(4+12*(0.5+0.5*math.cos(%s))*%s)'%(sg,STEP,MV)],'position':[0,'1.4*math.max(0.0,math.sin(%s+%d))*%s'%(STEP,o,MV),0]}
POSE['back']={'rightLeg':step_(0,1),'leftLeg':step_(180,-1)}; POSE['side']={'rightLeg':open_(0,1),'leftLeg':open_(180,-1)}
# ---- the fighting moves, written down once for both versions (moves.py): punch1 to punch5, rush1, rush2, guard, guardhit; each on foot and in the air, with and without a lock
from moves import MOVES as FIGHT
LENGTH={}; BOTH="(query.property('dbc:face') > 0 ? %s : %s)"
def keyed_(m,f):
    z=[k for k in m['keys']]; out={'%.4f'%(k[0]/20):f(k) for k in z}
    return out
def fight_(m,air,lock,rush):
    neutral=[m['len'],[0,0,0],[0,0,0],0,[0,0,0],[0,0,0],0,0]; M={**m,'keys':m['keys']+([neutral] if m['len'] and m is not FIGHT['guardhit'] else [])}; q={}
    q['rightArm']={'rotation':keyed_(M,lambda k:k[1])}; q['leftArm']={'rotation':keyed_(M,lambda k:k[2])}; q['body']={'rotation':keyed_(M,lambda k:[0,k[3],0])}
    stand='0.0' if air else MV
    for b,i,o in(('rightLeg',4,0),('leftLeg',5,180)): q[b]={'rotation':keyed_(M,lambda k:['%s*(1.0-%s)+57.3*math.cos(%s+%d)*%s'%(r4(k[i][0]),stand,STEP,o,stand) if not air else k[i][0],k[i][1],k[i][2]])}
    # the chest carries the head along: its twist is taken off again, so the eyes stay on the opponent
    q['head']={'rotation':keyed_(M,lambda k:['%s+%s'%(BOTH%(NOD,HX),r4(k[6])),'%s-(%s)'%(BOTH%('0.0',HY),r4(k[3])),0])}
    if air or rush: # the lean replaces the one of the flight; a rush follows the view up and down, as a dash does
        turn=TURN if lock else HY; turns=TURNS if lock else HY; look=NOD if lock else HX
        e=lambda k:'(%s+%s*%s)'%(r4(k[7]),look,r4(min(1,max(0,(k[7]-30)/20))))
        ks={'%.4f'%(k[0]/20):leanl_(e(k),turns,turn) for k in M['keys']}; q['root']={'rotation':{t:v['rotation'] for t,v in ks.items()},'position':{t:v['position'] for t,v in ks.items()}}
    return q
for k_,m_ in FIGHT.items():
    for air in(0,1):
        for lk in(0,1):
            rush=k_.startswith('rush')
            if lk and not air and not rush: continue # on foot the turn of the lock is an animation of its own
            n_=k_+('_fly' if air else '')+('_lock' if lk else ''); POSE[n_]=fight_(m_,air,lk,rush); LENGTH[n_]=20.0 if k_.startswith('guard') or not m_['len'] else m_['len']/20
# the stance: in the air it only lifts the fists of the flight, and stepping back or aside keeps its legs
for k_ in('fly_lock','back','side'):
    q_=dict(POSE[k_]); s_=POSE['stance_fly_lock' if k_=='fly_lock' else 'stance']
    for b_ in('rightArm','leftArm','body','head'): q_[b_]=s_[b_]
    n_='stance_fly_lock' if k_=='fly_lock' else 'stance_'+k_; POSE[n_]=q_; LENGTH[n_]=20.0
# opponents fight with the same moves (Fighter.strike, FighterRenderer.fight): whoever has arms and legs like a human's. The whole figure turns half the twist, the arms the rest
from arms import human
FOES={}; FOES_SEEN={}; TW=.5; FOE_MOVES=('punch1','punch2','kick1','punch4','kick2','hurt','hurt2','hurt3','flung','stance')
def foe_(h,m):
    K=m['keys']+([[m['len'],[0,0,0],[0,0,0],0,[0,0,0],[0,0,0],0,0]] if m['len'] else []); q={'whole':{'rotation':keyed_(K and {'keys':K},lambda k:[r4(k[7]),r4(k[3]*TW),0])}}
    for i,s in h['arms']: q['p%d'%i]={'rotation':keyed_({'keys':K},lambda k,a=(2 if s>0 else 1):[r4(k[a][0]),r4(k[a][1]+k[3]*(1-TW)),r4(k[a][2])])}
    for i,s in h['legs']: q['p%d'%i]={'rotation':keyed_({'keys':K},lambda k,a=(5 if s>0 else 4),o=(180 if s>0 else 0):['%s*(1.0-%s)+40*math.cos(%s+%d)*%s'%(r4(k[a][0]),MV,STEP,o,MV),r4(k[a][1]),r4(k[a][2])])}
    for i in h['head']: q['p%d'%i]={'rotation':keyed_({'keys':K},lambda k:['%s+%s'%(HX,r4(k[6])),'%s-(%s)'%(HY,r4(k[3]*TW)),0])}
    return q
FOE_ANIM={}
for n_,m_ in models.items():
    h_=human(n_,m_['parts'])
    if not h_: continue
    a_=json.dumps(h_)
    if a_ not in FOES_SEEN:
        z_=FOES_SEEN[a_]=len(FOES_SEEN)
        for k_ in FOE_MOVES: FOE_ANIM['animation.dbc.foe_%s_%d'%(k_,z_)]={'animation_length':FIGHT[k_]['len']/20 or 20.0,'override_previous_animation':True,'bones':foe_(h_,FIGHT[k_])}
    FOES[ids[n_]]=FOES_SEEN[a_]
w(RP+'/animations/dbc_foes.json',{'format_version':'1.8.0','animations':FOE_ANIM})
FOOT="(query.property('dbc:face') > 0 && query.property('dbc:face') < 361)" # 20 s long like the held poses (a looping one ended as soon as any other animation did), until the script puts the empty one in its place. It must override: the game plays an animation started by a script twice over on one's own figure, and added up the turn was double
w(RP+'/animations/dbc_lock.json',{'format_version':'1.8.0','animations':{'animation.dbc.lock':{'animation_length':20.0,'override_previous_animation':True,'bones':{'root':{'rotation':['%s ? 14*math.min(%s,0.0)*math.min(1.0,query.ground_speed) : 0.0'%(FOOT,WAY),TURNS.replace("query.property('dbc:face') > 0 ?",FOOT+' ?'),0]},'head':{'rotation':['%s ? %s : %s'%(FOOT,NOD,HX),'%s ? 0.0 : %s'%(FOOT,HY),0]}}}}})
