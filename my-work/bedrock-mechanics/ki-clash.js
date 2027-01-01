// Two strong attacks that meet push each other. Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.

// ---- Ki clashes: two strong attacks that meet push each other; every press pushes, whoever is faster wins (Clash.java) ----
const clashes = [], CLASH = { press: 0.034, foe: 0.0056, power: 0.0027, edge: 0.1, limit: 200, weak: 50, answers: 0.6 };
const strong = q => (q.type === 0 || q.type === 3 || q.type === 4 || q.type === 5) && !q.moon && !q.drill && !q.loose, clashOf = id => clashes.find(c => c.a.owner.id === id || c.b.owner.id === id);
function rivals(a, b) {
	if (!a?.isValid || !b?.isValid || a.id === b.id) return false; const p = a.typeId === "minecraft:player", q = b.typeId === "minecraft:player"; if (p && q) { const g = session(a).g?.id; return world.gameRules.pvp && !(g && g === session(b).g?.id); }
	const f = foe(p ? b : a); return p !== q && f?.m === ENEMY && f.st !== -2;
}
/** What an attack would take from the other side, as a share of its health. */
const bite = (q, on) => { const f = foe(on), d = f ? null : session(on).d; return Math.max(1e-6, q.damage / Math.max(1, f ? f.max : d ? R.maxBody(d) : 20)); };
function meet(q) {
	if (!strong(q) || q.clash || q.gone || !q.owner?.isValid) return false; const end = add(q.at, q.dir, q.speed);
	for (const o of shots) {
		if (o === q || o.clash || o.gone || o.dim.id !== q.dim.id || !rivals(q.owner, o.owner) || q.dir.x * o.dir.x + q.dir.y * o.dir.y + q.dir.z * o.dir.z > -0.5) continue;
		const l = Math.max(0.01, q.speed), k = clamp((o.at.x - q.at.x) * q.dir.x + (o.at.y - q.at.y) * q.dir.y + (o.at.z - q.at.z) * q.dir.z, 0, l + 1.5); if (dist(add(q.at, q.dir, k), o.at) > q.size + 2.2 && dist(end, o.at) > q.size + 2.2) continue;
		if (!strong(o)) { if (!o.drill && !o.moon) { puff(o.dim, "boom", o.at, 0xDDDDDD, 0.4); o.gone = true; } continue; } if (dist(q.from, o.from) < 2.5) continue; // a beam swallows small shots
		const raw = Math.max(1e-6, q.damage) / Math.max(1e-6, o.damage), r = bite(q, o.owner) / bite(o, q.owner); if (raw >= CLASH.weak) { o.gone = true; continue; } if (raw <= 1 / CLASH.weak) { q.gone = true; return true; }
		const way = sub(o.from, q.from), mid = sub(add(q.at, sub(o.at, q.at), 0.5), q.from), c = { a: q, b: o, at: clamp((mid.x * way.x + mid.y * way.y + mid.z * way.z) / (len(way) ** 2), 0.3, 0.7), age: 0, gap: [0, 0], feet: [{ ...q.owner.location }, { ...o.owner.location }], power: clamp(Math.log(r), -1.2, 1.2) * CLASH.power };
		q.clash = o.clash = c; clashes.push(c); for (const e of [q.owner, o.owner]) { const f = foe(e); if (f) { quiet(f); f.wind = 0; } else { const s = session(e); s.hold = null; } } try { q.dim.playSound("dbc.boom", c.a.at, { volume: 1 }); } catch { } return true;
	}
	return false;
}
/** The view cuts to the side: the meeting point in the middle, the player on the left, the opponent on the right; under it who is winning. */
function clashView(c, p, i) {
	const [q, o] = i ? [c.b, c.a] : [c.a, c.b], s = session(p), a = p.getHeadLocation(), heart = add(q.at, sub(add(a, sub(o.from, a), 0.5), q.at), 0.7), way = unit(sub(o.from, a)), l = Math.hypot(way.x, way.z), far = clamp(Math.max(dist(a, heart), dist(o.from, heart)) * 1.05 * (1 + 0.7 * Math.abs(way.y)), 5, 40), v = add(heart, { x: 0, y: -1, z: 0 }, far * 0.09); // neither fighter leaves the picture
	const spot = k => add(add(add(v, l > 0.05 ? { x: -way.z / l * k, y: 0, z: way.x / l * k } : { x: k, y: 0, z: 0 }, far), way, -far * 0.12), { x: 0, y: 1, z: 0 }, far * 0.2), room = to => { try { const h = p.dimension.getBlockFromRay(v, unit(sub(to, v)), { maxDistance: dist(to, v), includePassableBlocks: false }); return h ? dist(add(h.block.location, h.faceLocation), v) : dist(to, v); } catch { return dist(to, v); } };
	if (!s.view) { const r = room(spot(1)); s.view = { side: r < far * 0.7 && room(spot(-1)) > r ? -1 : 1, first: true }; } let at = spot(s.view.side); const free_ = room(at); if (free_ < dist(at, v) - 0.1) at = add(v, unit(sub(at, v)), Math.max(2.5, free_ - 0.4));
	if (c.age % 2 === 0 || s.view.first) p.camera.setCamera("minecraft:free", s.view.first ? { location: at, facingLocation: v } : { location: at, facingLocation: v, easeOptions: { easeTime: 0.15, easeType: "Linear" } }); s.view.first = false;
	const f = foe(o.owner), him = f ? NPC[f.kind] : o.owner.name, left = s.view.side > 0, part = clamp(i ? 1 - c.at : c.at, 0, 1), two = [p.name, him]; if (!left) two.reverse(); // the player's own colour is blue, on whichever side the player stands
	s.view.line = { cl: steps(left ? part : 1 - part, 1), cs: left ? "l" : "r", hot: system.currentTick - (s.pushed ?? -99) < 5 ? "y" : "n", cm: text("clash"), cn: plain(two[0]).slice(0, 18).padEnd(20) + plain(two[1]).slice(0, 18).padStart(20), cb: onPad(p) ? `${buttons(p)[6]} or ${buttons(p)[0]}, fast!` : p.inputInfo?.lastInputModeUsed === "Touch" ? "Tap jump fast!" : "Right click, fast!" };
}
/** Back to the player's own eyes. */
function clashViewEnd(p) { const s = session(p); if (!s.view) return; s.view = null; try { if (!s.lock) p.camera.clear(); } catch (e) { console.warn("[dbc] camera: " + e); } }
/** A press of any button that acts: use or jump (the game reports no punches into the air). True when it belonged to a clash, and for a moment afterwards, so nobody fires by accident. */
function push(p) {
	const c = clashOf(p.id), s = session(p); if (!c) return system.currentTick - (s.clashed ?? -99) < 12; const i = c.a.owner.id === p.id ? 0 : 1; if (system.currentTick - c.gap[i] < 2) return true; c.gap[i] = system.currentTick; c.at += i ? -CLASH.press : CLASH.press; s.pushed = system.currentTick; return true;
}
function endClash(c, won) {
	clashes.splice(clashes.indexOf(c), 1);
	for (const q of [c.a, c.b]) { q.clash = null; if (q !== won) q.gone = true; if (q.owner?.isValid && q.owner.typeId === "minecraft:player") { const s = session(q.owner); s.clashed = system.currentTick; clashViewEnd(q.owner); q.owner.removeEffect("slowness"); if (won) say(q.owner, q === won ? "clash_won" : "clash_lost"); } }
	if (!won) return; const lost = won === c.a ? c.b : c.a; puff(won.dim, "boom", won.at, 0xFFFFFF, 2.5); try { won.dim.playSound("dbc.boom", won.at, { volume: 1.2 }); } catch { }
	won.damage *= 1.5; won.age = 0; won.struck = null; won.hit = null; won.speed = Math.max(1.6, won.speed); if (lost.owner?.isValid) { if (foe(lost.owner)) hold(lost.owner, 25, false); won.dir = unit(sub(add(lost.owner.location, { x: 0, y: 1, z: 0 }), won.at)); }
}
function clashTick() {
	for (const c of [...clashes]) {
		const left = [c.a, c.b].map((q, i) => !q.e.isValid || !q.owner?.isValid || q.owner.dimension.id !== q.dim.id || dist(q.owner.location, c.feet[i]) > 5 || q.owner.typeId === "minecraft:player" && !(session(q.owner).d?.body > 0)); if (left[0] || left[1]) { endClash(c, left[0] && left[1] ? null : left[0] ? c.b : c.a); continue; }
		c.age++; c.at += c.power; [c.a, c.b].forEach((q, i) => { if (q.owner.typeId === "minecraft:player") { const s = session(q.owner); pose(q.owner, s, q.gun || "fire", 6); if (c.age % 10 === 1) q.owner.addEffect("slowness", 20, { amplifier: 6, showParticles: false }); if (s.fly) s.fly.y = c.feet[i].y; else if (!q.owner.isOnGround && Math.abs(q.owner.location.y - c.feet[i].y) > 0.05) q.owner.teleport(c.feet[i]); } else { c.at += (i ? -1 : 1) * CLASH.foe * (0.75 + Math.random() * 0.5); try { q.owner.clearVelocity(); q.owner.teleport(c.feet[i], { facingLocation: (i ? c.a : c.b).owner.getHeadLocation() }); } catch { } } }); // everyone stays where they let go, in the air too
		const v = add(c.a.from, sub(c.b.from, c.a.from), clamp(c.at, 0, 1)); for (const q of [c.a, c.b]) { q.at = { ...v }; q.age = Math.min(q.age, 50); q.e.teleport(v); }
		[c.a, c.b].forEach((q, i) => { if (q.owner.typeId === "minecraft:player") guardRun("view", () => clashView(c, q.owner, i)); });
		if (c.age % 2 === 0) { const k = clamp(dist(c.a.from, c.b.from) / 16, 0.8, 2.6); for (let i = 0; i < 9; i++) { const n = unit({ x: Math.random() - 0.5, y: Math.random() - 0.5, z: Math.random() - 0.5 }), rgb = R.RGB[(i % 2 ? c.a : c.b).color], far = k * (1.6 + Math.random() * 2.4); for (let j = 1; j <= 5; j++) puff(c.a.dim, "beam", add(v, n, far * j / 5), rgb, k * 0.42 * (1.1 - j / 5)); } puff(c.a.dim, "beam", v, 0xFFFFFF, 1.5 * k); puff(c.a.dim, "boom", v, R.RGB[(c.age % 4 ? c.a : c.b).color], 2.2 * k); }
		if (c.age % 2 === 0) { puff(c.a.dim, "boom", add(v, { x: Math.random() - 0.5, y: Math.random() - 0.5, z: Math.random() - 0.5 }), 0xFFFFFF, 0.8 + Math.random() * 0.6); puff(c.a.dim, "spark", v, 0xFFFFFF); } if (c.age % 25 === 0) try { c.a.dim.playSound("dbc.boom", v, { volume: 0.5 }); } catch { }
		if (c.at >= 1 - CLASH.edge || c.at <= CLASH.edge || c.age >= CLASH.limit) endClash(c, c.at >= 0.5 ? c.a : c.b);
	}
}
/** An opponent that sees a strong attack coming and knows one itself lets go of it at once. */
function coming(p, q) {
	if (!strong(q)) return; for (const f of F.values()) {
		if (f.m !== ENEMY || f.o !== p.id || !alive(f) || f.held > 0 || f.st === -2 || clashOf(f.e.id)) continue; const far = dist(f.e.location, p.location), k = unit(sub(add(f.e.location, { x: 0, y: 1, z: 0 }), q.at)); if (far < 4.5 || far > 48 || k.x * q.dir.x + k.y * q.dir.y + k.z * q.dir.z < 0.96) continue;
		const can = (SUPER[f.kind] ?? []).map((a, i) => [a, i]).filter(([a]) => a.t === "beam" || a.t === "spiral" || a.t === "ball" && a.size > 1); if (!can.length || Math.random() >= CLASH.answers) continue;
		quiet(f); f.sup = 0; f.pick = can[rnd(can.length)][1]; f.wind = 1; const s = session(p); s.msg = `§c${NPC[f.kind]}: ${SUPER[f.kind][f.pick].name}!`; s.msgUntil = system.currentTick + 45; guardRun("answer", () => special(p, s, f)); return;
	}
}
