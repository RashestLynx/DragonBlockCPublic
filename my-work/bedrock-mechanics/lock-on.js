// Lock on: camera, marker, and the fighter who always faces the opponent. Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.

// ---- Lock on (my wish): the camera stays behind the player and on one opponent, attacks fly at it ----
const LOCK = { reach: 40, sense: 6, hold: 9 }, chest = e => add(e.location, { x: 0, y: 1, z: 0 });
const evil = e => { const f = foe(e); if (f) return f.m === ENEMY || f.m === WILD; try { return e.matches({ families: ["monster"] }); } catch { return false; } };
/** Friends, masters, townspeople, one's own group and things are no targets. */
function lockable(p, e) {
	try {
		if (!e.isValid || e.id === p.id || e.typeId.startsWith("dbc:ki_") || RIDES[e.typeId]) return false; const f = foe(e); if (f) return f.m === ENEMY && f.o === p.id || f.m === WILD || f.m === SPAR && f.o === p.id; if (e.typeId.startsWith("dbc:")) return false;
		if (e.typeId === "minecraft:player") { const s = session(p), t = session(e); return !t.inside && !(s.g.id && s.g.id === t.g.id) && e.getGameMode() !== "Spectator"; } return (e.getComponent("minecraft:health")?.currentValue ?? 0) > 0;
	} catch { return false; }
}
const seesIt = (p, e) => { const a = p.getHeadLocation(), v = sub(chest(e), a), l = len(v); try { return l < 1 || !p.dimension.getBlockFromRay(a, unit(v), { maxDistance: l, includePassableBlocks: false, includeLiquidBlocks: false }); } catch { return true; } };
/** Where the player aims: at the opponent while locked on, else where the player looks. */
const aim = (p, s) => { const e = s.lock?.e; try { if (e?.isValid) return unit(sub(chest(e), p.getHeadLocation())); } catch { } return p.getViewDirection(); };
/** side 0: whoever is nearest to the middle of the view, opponents before animals; -1 or 1: the next one to the left or right; 9: the nearest opponent on any side. */
function findLock(p, s, side, not) {
	const eye = p.getHeadLocation(), look = aim(p, s), reach = side === 9 ? 30 : LOCK.reach + LOCK.sense * (s.d.skills[6] ?? 0), yaw = v => Math.atan2(-v.x, v.z) * 180 / Math.PI; let best = null, least = Infinity;
	for (const e of p.dimension.getEntities({ location: p.location, maxDistance: reach })) {
		if (e.id === not?.id || !lockable(p, e)) continue; const v = sub(chest(e), eye), far = len(v), u = unit(v), c = u.x * look.x + u.y * look.y + u.z * look.z; let n;
		if (side === 9) { if (!evil(e)) continue; n = far; } else if (side === 0) { if (c < (onPad(p) ? 0.8 : 0.9)) continue; n = (1 - c) * 3 + far / reach * 0.4 - (evil(e) ? 0.3 : 0); }
		else { const t = ((yaw(v) - yaw(look) + 540) % 360 - 180) * side; if (t < 0.5 || t > 110 || !evil(e) && not && evil(not)) continue; n = t + far / reach * 10; }
		if (n < least && seesIt(p, e)) { least = n; best = e; }
	}
	return best;
}
function lockOn(p, s, e) { const was = s.lock; s.lock = { e, bad: evil(e), t: 0, hidden: 0, first: !was, strafe: was?.strafe ?? false }; sound(p, "teleport", 0.25); }
function unlock(p, s, quiet_) { if (!s.lock) return; const l = s.lock; s.lock = null; if (!quiet_) s.lockWait = -1; try { if (l.strafe) p.runCommand("controlscheme @s clear"); if (!s.view) p.camera.clear(); } catch (e) { console.warn("[dbc] lock: " + e); } }
/** Where the drawn figure looks while locked on; without a direction it moves as usual again. */
function faceTo(p, s, yaw, tilt = 0) { const a = yaw === undefined ? 0 : ((Math.round(yaw) % 360) + 360) % 360 + (s.fly ? 361 : 1), b = yaw === undefined ? 0 : Math.round(tilt); try { if (a !== (s.face ?? 0)) { p.setProperty("dbc:face", a); s.face = a; } if (b !== (s.nod ?? 0)) { p.setProperty("dbc:nod", b); s.nod = b; } } catch { } }
/** Every tick: sneaking for a moment while looking at an opponent locks on; then the camera follows. */
/** Four corners round the opponent that close in when it is taken and go from gold to red as it weakens, below them how far away it is. Only the player who is locked on sees them (LockOn.hud). */
function lockFrame(p, l, a, v) {
	try {
		const top = l.e.getHeadLocation().y + 0.35, low = l.e.location.y, half = Math.max(0.45, (top - low) / 2), mid = { x: v.x, y: (top + low) / 2, z: v.z }, eye = l.eye ?? add(a, { x: 0, y: 0.5, z: 0 }), way = sub(eye, mid), far = Math.max(1, len(way)), out = Math.min(far * 0.4, (WIDE[foe(l.e)?.kind] ?? 0.6) / 2 + 0.5), k = (far - out) / far, at = add(mid, unit(way), out), [hp, max] = lifeOf(l.e), m = new MolangVariableMap(), r = (half * 1.12 + Math.max(0, 5 - l.t) * 0.18) * k;
		m.setColorRGB("variable.color", { red: 1, green: clamp(hp / Math.max(1, max), 0, 1) * 0.78, blue: 0.19 }); m.setFloat("variable.size", r); m.setFloat("variable.far", 0); p.spawnParticle("dbc:lock", at, m);
		const n = new MolangVariableMap(); n.setColorRGB("variable.color", { red: 1, green: 1, blue: 1 }); n.setFloat("variable.size", 0.022 * (far - out)); n.setFloat("variable.far", Math.min(127, Math.trunc(dist(l.e.location, p.location)))); p.spawnParticle("dbc:meters", add(at, { x: 0, y: -1, z: 0 }, r + 0.035 * (far - out)), n);
	} catch { } // it has just left the loaded land
}
function lockTick(p, s, now) {
	const l = s.lock; if (!l) { if (s.face !== 0) { s.face = s.nod = undefined; try { p.setProperty("dbc:face", 0); p.setProperty("dbc:nod", 0); s.face = s.nod = 0; } catch { } }
		if (!ducks(p)) { s.lockWait = 0; return; } if (s.lockWait < 0 || ltHeld(s, now) || s.hold || s.view || !s.d || s.d.items || s.game || s.inside) return; // whatever is in the hand, as in Java
		s.lockWait = (s.lockWait ?? 0) + 1; if (s.swaps && isGrip(held(p)?.typeId)) return; const hold = onPad(p) ? 3 : LOCK.hold; if (s.lockWait < hold || (s.lockWait - hold) % 3) return; const e = findLock(p, s, 0); if (e) { lockOn(p, s, e); s.padLock = now; } else if (s.lockWait === hold + 9 && !s.fly && p.dimension.getEntities({ location: p.location, maxDistance: 24 }).some(e => e.id !== p.id && evil(e))) say(p, "lock_none"); return;
	}
	if (ducks(p) && !s.padSneak && !(s.swaps && isGrip(held(p)?.typeId)) && now - (s.padLock ?? -99) > 8 && onPad(p) && !s.fly && !s.grip && !s.hold) { s.padSneak = true; return unlock(p, s); } s.padSneak = ducks(p);
	if (s.game || s.inside || s.busy || dead(s)) return unlock(p, s); let ok = false; try { ok = l.e.isValid && l.e.dimension.id === p.dimension.id && lockable(p, l.e); } catch { }
	if (!ok) { const e = l.bad ? findLock(p, s, 9) : null; if (e) lockOn(p, s, e); else unlock(p, s); return; }
	if (dist(l.e.location, p.location) > LOCK.reach + LOCK.sense * (s.d.skills[6] ?? 0) + 12) return unlock(p, s); if (now % 5 === 0) { l.hidden = seesIt(p, l.e) ? 0 : l.hidden + 5; if (l.hidden > 60) return unlock(p, s); }
	l.t++; if (s.view) { l.first = true; faceTo(p, s); return; } // a Ki clash has the camera to itself
	const deg = 180 / Math.PI, a = p.getHeadLocation(), v = chest(l.e), w = sub(v, a), n = Math.hypot(w.x, w.z), f = n > 0.8 ? { x: w.x / n, y: 0, z: w.z / n } : l.way ?? forward(p); l.way = f;
	/* The fighter looks straight at the opponent, every tick (my wish): the control scheme alone turns the body in steps of 45 degrees, and only while walking. setRotation counts for the server only - the player's own game leaves it alone while the camera is held - so faceTo sends the direction to the drawn figure (looks.py). */ const yaw = Math.atan2(-f.x, f.z) * deg, tilt = clamp(-Math.atan2(w.y, Math.max(n, 0.8)) * deg, -89, 89); faceTo(p, s, yaw, tilt); try { p.setRotation({ x: tilt, y: yaw }); } catch (e) { if (!s.noTurn) { s.noTurn = true; console.warn("[dbc] turn: " + e); } } lockFrame(p, l, a, v); if (l.t % 2 && !l.first) return;
	/* An opponent passing right above or below turns the direction half round at once: the camera then swings after it, 15 degrees a tick */ const off = l.first || l.camYaw === undefined ? 0 : ((yaw - l.camYaw + 540) % 360 + 360) % 360 - 180, turned = clamp(off, -30, 30), cam = l.camYaw = yaw - off + turned, cx = -Math.sin(cam / deg), cz = Math.cos(cam / deg);
	let at = add(add(add(a, { x: cx, y: 0, z: cz }, -5.2), { x: -cz, y: 0, z: cx }, 1.1), { x: 0, y: clamp(0.7 - w.y * 0.12, 0.2, 2.4), z: 0 }); const back = sub(at, a), far = len(back);
	try { const h = p.dimension.getBlockFromRay(a, unit(back), { maxDistance: far + 0.3, includePassableBlocks: false, includeLiquidBlocks: false }); if (h) at = add(a, unit(back), Math.max(0.6, dist(add(h.block.location, h.faceLocation), a) - 0.4)); } catch { }
	/* from head to foot the fighter stays in the picture, as long as the opponent does too */ const g = sub(v, at), side = Math.max(0.5, Math.hypot(at.x - a.x, at.z - a.z)), aim = -Math.atan2(g.y, Math.hypot(g.x, g.z)) * deg, low = Math.atan2(at.y - p.location.y, side) * deg - 25, high = Math.atan2(at.y - a.y - 0.4, side) * deg + 28, rotation = { x: clamp(clamp(aim, low, high), Math.max(-89, aim - 27), Math.min(89, aim + 27)), y: ((cam + 180) % 360 + 360) % 360 - 180 }; // the camera looks along the line from the fighter to the opponent, as in Java
	l.eye = at; p.camera.setCamera("minecraft:free", l.first ? { location: at, rotation } : { location: at, rotation, easeOptions: { easeTime: 0.15, easeType: "Linear" } }); l.first = false;
	if (!l.strafe && l.t >= 4 && (l.t < 60 || l.t % 20 === 0)) try { l.strafe = p.runCommand("controlscheme @s set camera_relative_strafe").successCount > 0; } catch { } // the eyes stay on the opponent and the stick walks around it; the game takes this only once the camera stands
}
