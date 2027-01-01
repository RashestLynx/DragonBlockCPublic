// Ki attacks tear up the ground, a few rows a tick. Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.

/** Ki attacks tear up the ground, the stronger the wider: row by row, a few rows a tick. */
function dig(q) {
	const r = q.crater ?? 0; q.crater = 0; if (!(r > 0) || q.moon || !CONFIG.worldDamage || q.owner.typeId !== "minecraft:player" && !CONFIG.enemyWorldDamage) return; const at = { ...q.at }, dim = q.dim, w = region({ dimension: dim, location: at }); if (!["", "namek", "vegeta", "minecraft:nether", "minecraft:the_end"].includes(w)) return;
	const cx = Math.floor(at.x), cy = Math.floor(at.y), cz = Math.floor(at.z), k = Math.ceil(r), deep = R.deep(r); const guard = dim.id === "minecraft:overworld" && sacred(cx - k, cz - k, cx + k, cz + k); kept ??= KEPT.filter(id => BlockTypes.get(id)); const { min, max } = dim.heightRange, seen = new Map(), no = (x, z) => { const i = x + "," + z; let v = seen.get(i); if (v === undefined) seen.set(i, v = sacred(x, z, x, z)); return v; };
	if (r > 9) { for (let i = 0; i < r / 3; i++) puff(dim, "boom", add(at, { x: (Math.random() - 0.5) * r * 1.2, y: Math.random() * r * 0.3, z: (Math.random() - 0.5) * r * 1.2 }), R.RGB[q.color] ?? 0xFFFFFF, r / 3); try { dim.playSound("dbc.boom", at, { volume: 4 }); } catch { } }
	let rows = 0; system.runJob((function* () {
		for (let y = Math.min(k, max - 1 - cy); y >= -k && cy + y >= min; y--) for (let z = -k; z <= k; z++) {
			const rough = r - Math.min(0.12 * r, 1.2) * Math.random(), l = rough * rough - (y < 0 ? (y / deep) ** 2 : y * y) - z * z; if (l < 0) continue; const x = Math.floor(Math.sqrt(l)); let a = cx - x, b = cx + x;
			// beside a building the row ends where its ground begins
			if (guard) { while (a <= b && no(a, cz + z)) a++; let e = a; while (e <= b && !no(e, cz + z)) e++; b = e - 1; if (a > b) continue; }
			try { dim.fillBlocks(new BlockVolume({ x: a, y: cy + y, z: cz + z }, { x: b, y: cy + y, z: cz + z }), "minecraft:air", { blockFilter: { excludeTypes: kept }, ignoreChunkBoundErrors: true }); } catch (e) { console.warn("[dbc] crater: " + e); return; } if (++rows % 4 === 0) yield;
		}
	})());
}
