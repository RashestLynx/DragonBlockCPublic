"""Finds the Bedrock twin of every Java block state: python tools/bedrock_table.py STATES.txt TABLE.txt  (STATES from ToBedrock states, build/bedrock_blocks.json from the Bedrock server)."""
import json,sys,struct,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); D=json.load(open(R+'/build/bedrock_blocks.json')); B={k[10:]:v for k,v in D['B'].items() if k.startswith('minecraft:')}; VALID=D['S']; VERSION=18168865
LEG={'old_leaf_type','new_leaf_type','old_log_type','new_log_type','wood_type','wall_block_type','double_plant_type','top_slot_bit','coral_color','coral_hang_type_bit','stone_slab_type','stone_slab_type_2','stone_slab_type_3','stone_slab_type_4','color','stone_type','dirt_type','sand_type','sand_stone_type','flower_type','tall_grass_type','prismarine_block_type','stone_brick_type','monster_egg_stone_type','chisel_type','sapling_type','sponge_type','cracked_state_','torch_type','structure_void_type','chemistry_table_type'}
def keys(n):
    s=dict(B[n]); [s.pop(k,None) for k in LEG if not(k=='stone_type')]
    if 'minecraft:cardinal_direction' in s: s.pop('direction',None); s.pop('facing_direction',None)
    if 'minecraft:facing_direction' in s: s.pop('facing_direction',None)
    if 'minecraft:block_face' in s: s.pop('facing_direction',None)
    if n.startswith('dead_') and 'coral' in n or 'coral' in n: s.pop('dead_bit',None)
    if n.endswith('_wall_fan'): s={'coral_direction':0}
    return s
SAME={'oak_door':'wooden_door','oak_trapdoor':'trapdoor','oak_button':'wooden_button','oak_pressure_plate':'wooden_pressure_plate','oak_fence_gate':'fence_gate','snow_block':'snow','snow':'snow_layer','stone_slab':'normal_stone_slab','stone_stairs':'normal_stone_stairs','cobblestone_stairs':'stone_stairs','prismarine_brick_stairs':'prismarine_bricks_stairs','end_stone_brick_stairs':'end_brick_stairs','dirt_path':'grass_path','dead_bush':'deadbush','sugar_cane':'reeds','cobweb':'web','lily_pad':'waterlily','jack_o_lantern':'lit_pumpkin','melon':'melon_block','terracotta':'hardened_clay','bricks':'brick_block','nether_bricks':'nether_brick','red_nether_bricks':'red_nether_brick','end_stone_bricks':'end_bricks','magma_block':'magma','note_block':'noteblock','spawner':'mob_spawner','rooted_dirt':'dirt_with_roots','small_dripleaf':'small_dripleaf_block','big_dripleaf_stem':'big_dripleaf','kelp_plant':'kelp','tall_seagrass':'seagrass','flowering_azalea_leaves':'azalea_leaves_flowered','cave_vines_plant':'cave_vines','wall_torch':'torch','soul_wall_torch':'soul_torch','redstone_wall_torch':'redstone_torch','copper_wall_torch':'copper_torch','water_cauldron':'cauldron','stonecutter':'stonecutter_block','tripwire':'trip_wire','powered_rail':'golden_rail','cave_air':'air','void_air':'air','beetroots':'beetroot','light_gray_glazed_terracotta':'silver_glazed_terracotta','waxed_copper_block':'waxed_copper','attached_melon_stem':'melon_stem','attached_pumpkin_stem':'pumpkin_stem','mangrove_propagule':'mangrove_propagule','slime_block':'slime','skeleton_wall_skull':'skeleton_skull','player_wall_head':'player_head','oak_sign':'standing_sign','oak_wall_sign':'wall_sign','dark_oak_sign':'darkoak_standing_sign','dark_oak_wall_sign':'darkoak_wall_sign','chain':'iron_chain','twisting_vines_plant':'twisting_vines','weeping_vines_plant':'weeping_vines','repeater':'unpowered_repeater','comparator':'unpowered_comparator','infested_stone':'infested_stone','bamboo_sapling':'bamboo_sapling','nether_portal':'portal'}
F6={'down':0,'up':1,'north':2,'south':3,'west':4,'east':5}; F4={'south':0,'west':1,'north':2,'east':3}; ST={'east':0,'west':1,'south':2,'north':3}; OPP={'north':'south','south':'north','east':'west','west':'east'}; DOOR={'east':'south','south':'west','west':'north','north':'east'}
RAIL=dict(north_south=0,east_west=1,ascending_east=2,ascending_west=3,ascending_north=4,ascending_south=5,south_east=6,south_west=7,north_west=8,north_east=9)
odd={}; USUAL={}
for x in open(R+'/build/make/usual.txt',encoding='utf8'): a,_,b=x.strip().partition('}'); USUAL[a[6:]]=dict(y.split('=') for y in b[1:-1].split(',')) if b else {}
def twin(s):
    """(name, states, stands in water)"""
    j,_,p=s.partition('['); p=dict(x.split('=') for x in p[:-1].split(',')) if p else {}; p={**USUAL.get(j,{}),**p}; ns,j=j.split(':'); t=lambda k:p.get(k)=='true'; f=p.get('facing'); wet=t('waterlogged') or j in('kelp','kelp_plant','seagrass','tall_seagrass')
    if ns=='dbcport': return 'dbc:'+j,({'minecraft:cardinal_direction':f,'dbc:open':t('open')} if j=='medical_pod_door' else {'dbc:lit':t('lit')} if j=='gravity_device' else {}),False
    n=SAME.get(j,j)
    if j.endswith('_bed'): n='bed'
    elif j.startswith('potted_'): n='flower_pot'
    elif j.endswith('_wall_banner'): n='wall_banner'
    elif j.endswith('_banner'): n='standing_banner'
    elif j.endswith('_slab') and p.get('type')=='double': n=n.replace('_slab','_double_slab')
    elif j=='cave_vines' and t('berries'): n='cave_vines_head_with_berries'
    elif j=='cave_vines_plant' and t('berries'): n='cave_vines_body_with_berries'
    elif j in('redstone_torch','redstone_wall_torch') and p.get('lit')=='false': n='unlit_redstone_torch'
    elif j.endswith('_sign') and not j.endswith(('_wall_sign','_hanging_sign')) and n==j: n=j.replace('_sign','_standing_sign')
    elif j=='redstone_lamp' and t('lit'): n='lit_redstone_lamp'
    if n not in B: odd[j]=odd.get(j,0)+1; return 'minecraft:air',{},False
    q=keys(n); u={}
    if j.endswith('_stairs'): u={'minecraft:corner':p['shape'].replace('straight','none'),'upside_down_bit':p['half']=='top','weirdo_direction':ST[f]}
    elif j.endswith('_slab'): u={'minecraft:vertical_half':'top' if p['type']=='top' else 'bottom'}
    elif j.endswith('_wall') and 'north' in p: u={'wall_post_bit':t('up'),**{'wall_connection_type_'+k:p[k].replace('low','short') for k in OPP}}
    elif j.endswith('_door'): u={'door_hinge_bit':p['hinge']=='right','minecraft:cardinal_direction':DOOR[f],'open_bit':t('open'),'upper_block_bit':p['half']=='upper'}
    elif j.endswith('_trapdoor'): u={'direction':ST[f],'open_bit':t('open'),'upside_down_bit':p['half']=='top'}
    elif j.endswith('_fence_gate'): u={'in_wall_bit':t('in_wall'),'open_bit':t('open'),'minecraft:cardinal_direction':f}
    elif j.endswith('_button'): u={'button_pressed_bit':False,'facing_direction':{'floor':1,'ceiling':0}.get(p['face'],F6[f])}
    elif j.endswith('_leaves'): u={'persistent_bit':t('persistent'),'update_bit':False}
    elif 'wall_torch' in j: u={'torch_facing_direction':OPP[f]}
    elif j.endswith('torch'): u={'torch_facing_direction':'top'}
    elif j in('water','lava'): u={'liquid_depth':int(p['level'])}
    elif j=='bubble_column': u={'drag_down':t('drag')}
    elif j=='tall_seagrass': u={'sea_grass_type':'double_top' if p['half']=='upper' else 'double_bot'}
    elif j in('kelp','kelp_plant'): u={'kelp_age':min(25,int(p.get('age',15)))}
    elif j=='sea_pickle': u={'cluster_count':int(p['pickles'])-1,'dead_bit':not wet}
    elif j.endswith('_coral_wall_fan'): u={'coral_direction':{'west':0,'east':1,'north':2,'south':3}[f]}
    elif j=='snow': u={'height':int(p['layers'])-1}
    elif j=='farmland': u={'moisturized_amount':int(p['moisture'])}
    elif 'upper_block_bit' in q and 'half' in p: u={'upper_block_bit':p['half']=='upper'}; u.update({'minecraft:cardinal_direction':f} if j=='small_dripleaf' else {})
    elif j=='vine': u={'vine_direction_bits':sum(v for k,v in(('south',1),('west',2),('north',4),('east',8)) if t(k))}
    elif 'multi_face_direction_bits' in q: u={'multi_face_direction_bits':sum(1<<i for i,k in enumerate(('down','up','south','west','north','east')) if t(k))}
    elif j in('pointed_dripstone','sulfur_spike'): u={'dripstone_thickness':p['thickness'].replace('tip_merge','merge'),'hanging':p['vertical_direction']=='down'}
    elif 'rail_direction' in q: u={'rail_direction':RAIL[p['shape']]}; u.update({'rail_data_bit':t('powered')} if 'rail_data_bit' in q else {})
    elif j=='bamboo': u={'bamboo_stalk_thickness':'thick' if p['age']=='1' else 'thin','bamboo_leaf_size':{'none':'no_leaves','small':'small_leaves','large':'large_leaves'}[p['leaves']],'age_bit':p['stage']=='1'}
    elif j=='beetroots': u={'growth':[0,3,5,7][int(p['age'])]}
    elif j in('attached_melon_stem','attached_pumpkin_stem'): u={'growth':7,'facing_direction':F6[f]}
    elif 'growing_plant_age' in q or 'twisting' in j or 'weeping' in j: u={k:min(25,int(p.get('age',0))) for k in q if 'age' in k}
    elif j in('big_dripleaf','big_dripleaf_stem'): u={'big_dripleaf_head':j=='big_dripleaf','big_dripleaf_tilt':'none','minecraft:cardinal_direction':f}
    elif 'growth' in q: u={'growth':int(p['age']) if 'age' in p else int(p.get('flower_amount',p.get('segment_amount',1)))-1}; u.update({'minecraft:cardinal_direction':f} if f else {})
    elif j=='cocoa': u={'age':int(p['age']),'direction':F4[f]}
    elif j=='mushroom_stem': u={'huge_mushroom_bits':15 if t('up') and t('down') else 10}
    elif j.endswith('_mushroom_block'):
        a=1 if t('north') and not t('south') else 2 if t('south') and not t('north') else 0; b=1 if t('west') and not t('east') else 2 if t('east') and not t('west') else 0
        all_=all(t(k) for k in('north','south','east','west','up','down')); u={'huge_mushroom_bits':14 if all_ else 0 if not t('up') and not a and not b else {(1,1):1,(1,0):2,(1,2):3,(0,1):4,(0,0):5,(0,2):6,(2,1):7,(2,0):8,(2,2):9}[(a,b)]}
    elif j in('campfire','soul_campfire'): u={'extinguished':not t('lit'),'minecraft:cardinal_direction':f}
    elif j.endswith('lantern') and 'hanging' in p: u={'hanging':t('hanging')}
    elif j=='bell': u={'attachment':{'floor':'standing','ceiling':'hanging','single_wall':'side','double_wall':'multiple'}[p['attachment']],'direction':F4[f],'toggle_bit':False}
    elif j=='grindstone': u={'attachment':{'floor':'standing','ceiling':'hanging','wall':'side'}[p['face']],'direction':F4[f]}
    elif n=='bed': u={'direction':F4[f],'head_piece_bit':p['part']=='head','occupied_bit':False}
    elif j=='composter': u={'composter_fill_level':int(p['level'])}
    elif j=='water_cauldron': u={'cauldron_liquid':'water','fill_level':int(p['level'])*2}
    elif j=='cauldron': u={'cauldron_liquid':'water','fill_level':0}
    elif n=='flower_pot': u={'update_bit':True}
    elif n=='standing_banner' or n.endswith('standing_sign'): u={'ground_sign_direction':int(p['rotation'])}
    elif j in('bee_nest','beehive'): u={'direction':F4[f],'honey_level':int(p['honey_level'])}
    elif j=='turtle_egg': u={'turtle_egg_count':('one','two','three','four')[int(p['eggs'])-1]+'_egg'}
    elif j in('suspicious_sand','suspicious_gravel'): u={'hanging':False,'brushed_progress':0}
    elif j=='sculk_shrieker': u={'can_summon':t('can_summon'),'active':False}
    elif j=='creaking_heart': u={'pillar_axis':p['axis'],'natural':t('natural'),'creaking_heart_state':p['creaking_heart_state']}
    elif j=='pale_moss_carpet': u={'upper_block_bit':p['bottom']=='false',**{'pale_moss_carpet_side_'+k:p[k].replace('low','short') for k in OPP}}
    elif j=='pale_hanging_moss': u={'tip':t('tip')}
    elif j=='mangrove_propagule': u={'hanging':t('hanging'),'propagule_stage':int(p['age'])}
    elif j=='redstone_wire': u={**{'redstone_'+k:p[k] for k in OPP},'redstone_signal':int(p['power'])}
    elif j=='lever': u={'open_bit':t('powered'),'lever_direction':f if p['face']=='wall' else ('up' if p['face']=='floor' else 'down')+('_north_south' if f in('north','south') else '_east_west')}
    elif j=='end_portal_frame': u={'end_portal_eye_bit':t('eye'),'minecraft:cardinal_direction':f}
    elif j in('repeater','comparator'): u={'minecraft:cardinal_direction':f}
    elif j=='tripwire_hook': u={'attached_bit':t('attached'),'direction':F4[f],'powered_bit':False}
    elif j=='tripwire': u={'attached_bit':t('attached'),'suspended_bit':True}
    elif j in('copper_bulb',) or j.endswith('_copper_bulb'): u={'lit':t('lit'),'powered_bit':t('powered')}
    elif j=='potent_sulfur' and 'potent_sulfur_state' in p: u={'potent_sulfur_state':p['potent_sulfur_state']}
    elif j.endswith('_skull') or j.endswith('_head'): u={'facing_direction':F6[f] if f else 1}
    elif 'candles' in p: u={'candles':int(p['candles'])-1,'lit':t('lit')}
    elif j in('trial_spawner','vault'): u={'ominous':t('ominous')}; u.update({'minecraft:cardinal_direction':f} if f else {})
    elif j in('sand','red_sand'): pass
    else:
        if 'pillar_axis' in q: u['pillar_axis']=p.get('axis','y')
        for k in('north','south','east','west','up'):
            if 'minecraft:connection_'+k in q: u['minecraft:connection_'+k]=t(k)
        if f and 'minecraft:cardinal_direction' in q: u['minecraft:cardinal_direction']=f
        elif f and 'minecraft:block_face' in q: u['minecraft:block_face']=f
        elif f and 'facing_direction' in q: u['facing_direction']=F6[f]
        elif f and 'direction' in q: u['direction']=F4[f]
        elif f: odd['facing of '+j]=1
        if 'age' in q and 'age' in p: u['age']=int(p['age'])
    for k,v in u.items():
        assert k in q,(s,n,k,q); assert v in VALID[k] or v in(0,1) and any(isinstance(x,bool) for x in VALID[k]),(s,k,v,VALID[k])
        if 'minecraft:connection_' in k: pass
    q.update(u); return 'minecraft:'+n,q,wet
def nbt(name,st):
    o=bytearray(b'\n\0\0'); T=lambda t,k:o.extend(struct.pack('<bH',t,len(k))+k.encode()); S=lambda v:o.extend(struct.pack('<H',len(v))+v.encode())
    T(8,'name'); S(name); T(10,'states')
    for k in sorted(st):
        v=st[k]
        if any(isinstance(x,bool) for x in VALID.get(k,[v])): T(1,k); o.append(int(v))
        elif isinstance(v,int): T(3,k); o.extend(struct.pack('<i',v))
        else: T(8,k); S(v)
    o.append(0); T(3,'version'); o.extend(struct.pack('<i',VERSION)); o.append(0); return bytes(o)
BIO={'ocean':0,'plains':1,'desert':2,'windswept_hills':3,'forest':4,'taiga':5,'swamp':6,'river':7,'frozen_river':11,'snowy_plains':12,'mushroom_fields':14,'beach':16,'jungle':21,'sparse_jungle':23,'deep_ocean':24,'stony_shore':25,'snowy_beach':26,'birch_forest':27,'dark_forest':29,'snowy_taiga':30,'old_growth_pine_taiga':32,'windswept_forest':34,'savanna':35,'savanna_plateau':36,'badlands':37,'wooded_badlands':38,'warm_ocean':40,'lukewarm_ocean':42,'deep_lukewarm_ocean':43,'cold_ocean':44,'deep_cold_ocean':45,'frozen_ocean':46,'deep_frozen_ocean':47,'bamboo_jungle':48,'sunflower_plains':129,'windswept_gravelly_hills':131,'flower_forest':132,'ice_spikes':140,'old_growth_birch_forest':155,'old_growth_spruce_taiga':160,'windswept_savanna':163,'eroded_badlands':165,'jagged_peaks':182,'frozen_peaks':183,'snowy_slopes':184,'grove':185,'meadow':186,'lush_caves':187,'dripstone_caves':188,'stony_peaks':189,'deep_dark':190,'mangrove_swamp':191,'cherry_grove':192,'pale_garden':193}
POTS={'fern':'fern','dead_bush':'deadbush','azalea_bush':'azalea','flowering_azalea_bush':'flowering_azalea'}
LOOT={'chests/village/village_fisher':'chests/village/village_fisher','chests/pillager_outpost':'chests/pillager_outpost'}
if __name__=='__main__':
    out=[]; pots=[]; L=[x.rstrip('\n') for x in open(sys.argv[1],encoding='utf8')]+['minecraft:air','minecraft:water[level=0]','minecraft:kelp[age=25]','minecraft:seagrass','minecraft:gravel','minecraft:sand','minecraft:dirt','minecraft:clay','minecraft:stone','minecraft:bedrock','minecraft:deepslate[axis=y]']; done=set()
    for s in L:
        if s in done: continue
        done.add(s)
        if s.startswith(('biome ','box ')): continue
        n,q,wet=twin(s); out.append('S\t%s\t%s\t%d'%(s,nbt(n,q).hex(),wet)); b=s.split(':')[1].split('[')[0]
        if b.startswith('potted_') and b not in done: done.add(b); k=POTS.get(b[7:],b[7:]); pots.append('%s\t%s'%(b,nbt('minecraft:'+k,keys(k)).hex())) if k in B else odd.update({b:1})
    for k,v in BIO.items(): out.append('B\tminecraft:%s\t%d'%(k,v))
    open(sys.argv[2],'w',encoding='utf8',newline='\n').write('\n'.join(out)+'\n'); open(sys.argv[2]+'.pots','w',newline='\n').write(''.join(x+'\n' for x in pots)+''.join('L\t%s\t%s\n'%q for q in LOOT.items())); print(len(out),'lines; without a twin:',odd); print('unknown lands',[x for x in L if x.startswith('biome ') and x[16:] not in BIO])
