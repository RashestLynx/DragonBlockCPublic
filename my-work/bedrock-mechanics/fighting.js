// Two rows of punches and kicks, the chase after a thrown opponent, the rush, vanishing by a guard at the last moment, and showing the moves. Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.

/** Not in the original (Java: Melee.java, the same numbers): five punches in a row end in a blow that throws the opponent, a rush to whoever is locked on, vanishing by a guard at the last moment. */
const ROW = { n: 5, pause: 25, last: 1.5, thrown: 14, vanish: 6, again: 40, near: 3.6, far: 10, from: 7, to: 28, chases: 2, stop: 3 };
/** The two rows, taking turns: one with kicks, one with the fists alone. */
const ROWS = [["punch1", "punch2", "kick1", "kick2", "kick3"], ["punch1", "punch2", "punch3", "punch4", "punch5"]];
function row(p, s, e) {
	const now = system.currentTick, r = s.row; s.row = { id: e.id, n: r && r.id === e.id && now - r.at <= ROW.pause ? r.n + 1 : 1, at: now }; s.struck = s.fought = now; if (s.row.n === 1) s.rows = (s.rows ?? 0) + 1;
	const n = s.row.n, end = n >= ROW.n; if (fists(p)) fightMove(p, s, ROWS[s.rows + 1 & 1][n - 1]); impact(e, p, end ? 1 : 0); if (n > 1) say(p, end && flies(e) && able(p, s) ? "combo_chase" : "combo", n); if (end) s.row = null; return end;
}
/** What makes a blow heavy (Impact.java): the flash where it lands, and a small shake for the two who fight. */
function impact(e, by, power) {
	if (!e.isValid || !by?.isValid) return; const f = foe(e), v = unit(sub(by.location, e.location)), w = (WIDE[f?.kind] ?? 0.6) * 0.6, at = add(e.location, { x: v.x * w, y: (TALL[f?.kind] ?? 1.8) * (power ? 0.58 : 0.68), z: v.z * w });
	const dim = e.dimension; system.runTimeout(() => guardRun("impact", () => { puff(dim, "hit", at, power ? 0xFFD060 : 0xFFF2C0, power ? 1.3 : 0.55); if (power) puff(dim, "hit", at, 0xFFFFFF, 0.8); // when the fist is there
	for (const q of [e, by]) if (q.isValid && q.typeId === "minecraft:player") try { q.runCommand(`camerashake add @s ${power ? "0.22 0.3" : "0.06 0.12"} positional`); } catch { } }), 2);
}
const flies = e => e.isValid && (WIDE[foe(e)?.kind] ?? 0.6) <= 2 && foe(e)?.m !== SPAR, chaseCost = d => Math.trunc(R.maxStamina(d) * 0.1), able = (p, s) => s.d.release > 0 && s.d.stamina >= chaseCost(s.d);
/** Both stand still for a moment at the blow, then the opponent flies. */
const throws = [];
function fling(p, e, way) {
	if (!e.isValid) return; const f = foe(e), v = unit({ x: e.location.x - p.location.x, y: 0, z: e.location.z - p.location.z }); puff(p.dimension, "boom", add(e.location, { x: 0, y: 1, z: 0 }), 0xFFE9A0, 1.2); sound(p, "punch3", 1); if (!flies(e)) return; // giants stand firm
	if (f) f.thrown = system.currentTick + ROW.thrown + ROW.stop; throws.push({ e, v: way ?? { x: v.x * 1.5, y: 0.45, z: v.z * 1.5 }, wait: ROW.stop }); if (!way) { const s = session(p); s.prey = { e, at: system.currentTick, left: ROW.chases }; }
}
function throwsTick() {
	for (let i = throws.length - 1; i >= 0; i--) { const t = throws[i], e = t.e, man = e.isValid && e.typeId === "minecraft:player"; if (!e.isValid) { throws.splice(i, 1); continue; }
		try { if (t.wait-- > 0) { if (man) e.applyKnockback({ x: 0, z: 0 }, 0); else e.clearVelocity(); continue; } throws.splice(i, 1); if (man) { e.applyKnockback({ x: t.v.x * 2, z: t.v.z * 2 }, t.v.y); fightMove(e, session(e), "flung"); } else { e.clearVelocity(); e.applyImpulse(t.v); const f = foe(e); if (f) foeMove(f, "flung"); } } catch { } }
}
/** My wish, as in Xenoverse: the attack button after the blow that throws. Appears where the opponent is flying to and strikes it back, the second time down into the ground. Pressed too early it does nothing. */
function follow(p, s, now) {
	const q = s.prey, e = q?.e; if (!q) return false; const age = now - q.at; if (!e.isValid || q.left < 1 || age > ROW.to || e.dimension.id !== p.dimension.id || dist(e.location, p.location) > 32) { s.prey = null; return false; } if (!able(p, s) || clashOf(p.id) || s.rush) return false;
	if (!s.lock && p.getEntitiesFromViewDirection({ maxDistance: 4 }).some(h => h.entity.id !== e.id && !h.entity.typeId.startsWith("dbc:ki_"))) return false; if (age < ROW.from) return true;
	const old = p.location, w = 1.1 + (WIDE[foe(e)?.kind] ?? 0.6) / 2; let v = { x: e.location.x - old.x, y: 0, z: e.location.z - old.z }; v = len(v) < 0.1 ? forward(p) : unit(v);
	for (const [x, z] of [[v.x, v.z], [v.z, -v.x], [-v.z, v.x], [-v.x, -v.z]]) for (const up of [0, 0.5, 1, 1.5]) { const to = add(e.location, { x: x * w, y: up, z: z * w }); try { if (![0.1, 1, 1.7].every(y => { const b = p.dimension.getBlock(add(to, { x: 0, y, z: 0 })); return b && (b.isAir || b.isLiquid); })) continue; } catch { continue; }
		if (!free(p)) s.d.stamina -= chaseCost(s.d); s.dirty = true; s.safe = now + 10; for (let i = 0; i < 4; i++) { const k = i / 4; puff(p.dimension, "ghost", { x: old.x + (to.x - old.x) * k, y: old.y + (to.y - old.y) * k, z: old.z + (to.z - old.z) * k }, 0xBFE6FF); }
		p.teleport(to, { rotation: { x: 0, y: facing({ x, z }) } }); if (s.fly) s.fly.y = to.y; sound(p, "instant", 0.7); for (let i = throws.length - 1; i >= 0; i--) if (throws[i].e.id === e.id) throws.splice(i, 1); if (e.typeId !== "minecraft:player") try { e.clearVelocity(); } catch { }
		q.left--; q.at = now; s.strike = ROW.chases - q.left; s.struck = s.fought = now; fightMove(p, s, q.left ? "kick3" : "smash"); const last = !q.left; try { melee(p, s, e, 1); } finally { s.strike = 0; } say(p, "chased"); impact(e, p, 2);
		const c = { x: -x, z: -z }; fling(p, e, last ? { x: c.x * 0.7, y: -1.1, z: c.z * 0.7 } : { x: c.x * 1.5, y: 0.5, z: c.z * 1.5 }); if (last || !e.isValid) s.prey = null; return true; }
	s.prey = null; return false;
}
/** A punch at a locked opponent out of reach: shoot there and strike on arrival, for a twentieth of the Stamina. */
function rush(p, s, now) {
	const d = s.d, e = s.lock?.e, far = e?.isValid ? lockGap(p, e) : 99, cost = Math.trunc(R.maxStamina(d) * 0.05); if (s.rush) return true; if (far < ROW.near || far > ROW.far || now - (s.rushAt ?? -99) < 20 || d.release < 1 || d.stamina < cost) return false;
	s.rushAt = now; s.rush = { e, until: now + 14 }; if (!free(p)) d.stamina -= cost; s.dirty = true; sound(p, "dodge", 0.7); s.low = !s.low; fightMove(p, s, s.low ? "rush1" : "rush2"); return true;
}
const lockGap = (p, e) => Math.max(0, dist(e.location, p.location) - Math.max(0, (WIDE[foe(e)?.kind] ?? 0.6) / 2 - 0.3));
function rushTick(p, s, now) {
	const r = s.rush; if (!r) return; if (!r.e.isValid || clashOf(p.id)) { s.rush = null; return; } const far = lockGap(p, r.e), v = unit(sub(r.e.location, p.location));
	if (far > 2.4 && now < r.until) { puff(p.dimension, "ghost", p.location, 0xBFE6FF); const k = Math.min(1.4, 0.25 + far * 0.3); p.applyKnockback({ x: v.x * k, z: v.z * k }, clamp(v.y * k + 0.06, -0.9, 0.9)); if (s.fly) s.fly.y = p.location.y; return; }
	s.rush = null; p.applyKnockback({ x: 0, z: 0 }, 0); if (far < ROW.near) { s.lockHit = now; r.e.applyDamage(1, { cause: "entityAttack", damagingEntity: p }); }
}
/** Behind the attacker instead of being hit, for a tenth of the Stamina. */
function vanishFrom(p, s, e) {
	const d = s.d, now = system.currentTick, cost = Math.trunc(R.maxStamina(d) * 0.1); if (now - (s.sneakAt ?? -99) > ROW.vanish || now - (s.vanished ?? -99) < ROW.again || d.release < 1 || d.stamina < cost || s.hold) return false;
	const a = e.getRotation().y * Math.PI / 180, w = 1.6 + Math.max(0, (WIDE[foe(e)?.kind] ?? 0.6) / 2 - 0.3), b = { x: Math.sin(a) * w, z: -Math.cos(a) * w };
	for (const [x, z] of [[b.x, b.z], [b.z, -b.x], [-b.z, b.x], [-b.x, -b.z]]) for (const up of [0, 1]) { const to = add(e.location, { x, y: up, z }); try { if (![0.1, 1, 1.7].every(y => { const q = p.dimension.getBlock(add(to, { x: 0, y, z: 0 })); return q && (q.isAir || q.isLiquid); })) continue; } catch { continue; }
		s.vanished = now; if (!free(p)) d.stamina -= cost; s.dirty = true; s.safe = now + 20; puff(p.dimension, "boom", add(p.location, { x: 0, y: 1, z: 0 }), 0xFFFFFF, 0.8); p.teleport(to, { rotation: { x: 0, y: facing({ x, z }) } }); if (s.fly) s.fly.y = to.y; sound(p, "instant", 0.7); return true; }
	return false;
}

/** Locked on, a pose is played in the kind that faces the opponent with the whole body (looks.py); the fighting moves have a kind for the air, too. */
const kindOf = (s, name) => { const n = name + (s.fly && FIGHT[name] ? "_fly" : ""); return n + (s.lock && LOCKED.includes(n) ? "_lock" : ""); };

/** One of the fighting moves (moves.py, the same in both versions): it starts from the beginning every time, whatever was shown before. */
function fightMove(p, s, name) {
	if (s.hold || s.pose.startsWith("gun") || s.pose.startsWith("dance") || s.pose === "fire") return; const now = system.currentTick; s.move = { name, until: now + (FIGHT[name][1] || 3) }; s.pose = name; s.poseUntil = s.move.until + (name === "guardhit" ? 2 : 0); s.posing = true; s.poseAt = now; s.poseKind = kindOf(s, name);
	try { p.playAnimation("animation.dbc.pose_" + s.poseKind, { blendOutTime: 0.1 }); } catch { } if (/^(punch|kick|smash)/.test(name)) { s.fought = now; swipe(p, name); }
}
/** The streak behind a fist or a foot: a few small lights along its way. */
function swipe(p, name) {
	const f = forward(p), r = rightOf(p), kick = name.startsWith("kick"), side = kick || /[245]$|smash/.test(name) ? 1 : -1; for (let i = 0; i < 6; i++) { const k = i / 5, out = side * (kick ? 0.9 * (1 - k) : 0.5 * (1 - k * 0.8)), go = 0.35 + 0.65 * k, y = name === "kick3" || name === "punch4" ? 0.6 + 1.1 * k : name === "smash" ? 2.2 - 1.2 * k : kick ? 0.8 + 0.3 * k : 1.3 + 0.1 * k; puff(p.dimension, "beam", add(p.location, { x: f.x * go + r.x * out, y, z: f.z * go + r.z * out }), 0xE0F2FF, 0.05 + 0.09 * k); }
}
/** A Ki blast: thrown with the right and the left hand in turn. */
function kiBlast(p, s) { if (!fire(p, s, 1, 1)) return; s.blast = 10; sound(p, "blast", 0.7); s.blastAt = system.currentTick; s.palm = !s.palm; fightMove(p, s, s.palm ? "blast1" : "blast2"); }
/** Punches are shown with empty hands only; a sword keeps the game's own blow. */
const fists = (p, slot) => { const id = (slot === undefined ? held(p) : p.getComponent("minecraft:inventory").container.getItem(slot))?.typeId; return !id || bare(id) || isBlade(id); };
/** A blow into the air: left and right in turn. A blow that lands shows its own punch of the row. */
function swung(p) { const s = session(p), now = system.currentTick; if (!s.d || !fists(p) || now - (s.blastAt ?? -99) < 4 || now - (s.struck ?? -99) < 4 || now - (s.swungAt ?? -99) < 3) return; s.swungAt = now; s.left = !s.left; fightMove(p, s, s.left ? "punch1" : "punch2"); }
world.afterEvents.playerSwingStart?.subscribe(ev => guardRun("swing", () => { if (ev.swingSource && ev.swingSource !== "Attack") return; const p = ev.player; system.run(() => guardRun("swing", () => { if (p.isValid) swung(p); })); }));
