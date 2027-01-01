// Five punches in a row, the rush, vanishing by a guard at the last moment, and showing the moves. Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.

/** Not in the original (Java: Melee.java, the same numbers): five punches in a row end in a blow that throws the opponent, a rush to whoever is locked on, vanishing by a guard at the last moment. */
const ROW = { n: 5, pause: 25, last: 1.5, thrown: 14, vanish: 6, again: 40, near: 3.6, far: 10 };
function row(p, s, e) {
	const now = system.currentTick, r = s.row; s.row = { id: e.id, n: r && r.id === e.id && now - r.at <= ROW.pause ? r.n + 1 : 1, at: now }; s.struck = now; if (fists(p)) fightMove(p, s, "punch" + s.row.n); if (s.row.n > 1) say(p, "combo", s.row.n); if (s.row.n < ROW.n) return false; s.row = null; return true;
}
function fling(p, e) {
	if (!e.isValid) return; const f = foe(e), v = unit({ x: e.location.x - p.location.x, y: 0, z: e.location.z - p.location.z }); puff(p.dimension, "boom", add(e.location, { x: 0, y: 1, z: 0 }), 0xFFE9A0, 1.2); sound(p, "punch3", 1); if ((WIDE[f?.kind] ?? 0.6) > 2) return; // giants stand firm
	if (f) { if (f.m === SPAR) return; f.thrown = system.currentTick + ROW.thrown; } try { if (e.typeId === "minecraft:player") e.applyKnockback({ x: v.x * 3, z: v.z * 3 }, 0.45); else { e.clearVelocity(); e.applyImpulse({ x: v.x * 1.5, y: 0.45, z: v.z * 1.5 }); } } catch { }
}
/** A punch at a locked opponent out of reach: shoot there and strike on arrival, for a twentieth of the Stamina. */
function rush(p, s, now) {
	const d = s.d, e = s.lock?.e, far = e?.isValid ? lockGap(p, e) : 99, cost = Math.trunc(R.maxStamina(d) * 0.05); if (s.rush) return true; if (far < ROW.near || far > ROW.far || now - (s.rushAt ?? -99) < 20 || d.release < 1 || d.stamina < cost) return false;
	s.rushAt = now; s.rush = { e, until: now + 14 }; if (!free(p)) d.stamina -= cost; s.dirty = true; sound(p, "dodge", 0.7); s.low = !s.low; fightMove(p, s, s.low ? "rush1" : "rush2"); return true;
}
const lockGap = (p, e) => Math.max(0, dist(e.location, p.location) - Math.max(0, (WIDE[foe(e)?.kind] ?? 0.6) / 2 - 0.3));
function rushTick(p, s, now) {
	const r = s.rush; if (!r) return; if (!r.e.isValid || clashOf(p.id)) { s.rush = null; return; } const far = lockGap(p, r.e), v = unit(sub(r.e.location, p.location));
	if (far > 2.4 && now < r.until) { const k = Math.min(1.4, 0.25 + far * 0.3); p.applyKnockback({ x: v.x * k, z: v.z * k }, clamp(v.y * k + 0.06, -0.9, 0.9)); if (s.fly) s.fly.y = p.location.y; return; }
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
	try { p.playAnimation("animation.dbc.pose_" + s.poseKind, { blendOutTime: 0.1 }); } catch { }
}
/** A Ki blast: thrown with the right and the left hand in turn. */
function kiBlast(p, s) { if (!fire(p, s, 1, 1)) return; s.blast = 10; sound(p, "blast", 0.7); s.blastAt = system.currentTick; s.palm = !s.palm; fightMove(p, s, s.palm ? "blast1" : "blast2"); }
/** Punches are shown with empty hands only; a sword keeps the game's own blow. */
const fists = (p, slot) => { const id = (slot === undefined ? held(p) : p.getComponent("minecraft:inventory").container.getItem(slot))?.typeId; return !id || bare(id) || isBlade(id); };
/** A blow into the air: left and right in turn. A blow that lands shows its own punch of the row. */
function swung(p) { const s = session(p), now = system.currentTick; if (!s.d || !fists(p) || now - (s.blastAt ?? -99) < 4 || now - (s.struck ?? -99) < 4 || now - (s.swungAt ?? -99) < 3) return; s.swungAt = now; s.left = !s.left; fightMove(p, s, s.left ? "punch1" : "punch2"); }
world.afterEvents.playerSwingStart?.subscribe(ev => guardRun("swing", () => { if (ev.swingSource && ev.swingSource !== "Attack") return; const p = ev.player; system.run(() => guardRun("swing", () => { if (p.isValid) swung(p); })); }));
