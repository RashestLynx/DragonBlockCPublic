// The same for Bedrock: beard and eyes are layers over the player, chosen by two numbers. An add-on cannot see a skin, so the player says where the eyes are.
// Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.
/** What the form does to the hair. */
function hairForm(d) {
	const t = R.saiyan(d.race), s = d.state; if (d.mode === R.BEAST) return "beast"; if (d.mode === R.DESTROYER) return "destroyer"; if (d.mode >= R.INSTINCT + 1) return "silver"; if (!t || d.mode !== 0 || !(s > 0)) return "base";
	return s === 6 ? "ss3" : s === 14 ? "ss4" : s === 9 || s === 11 ? "god" : s === 10 ? R.rose(d) ? "rose" : "blue" : s === 15 ? R.rose(d) ? "rose" : "evolved" : s === 12 ? "lssj" : s === 13 ? "fury" : s === 3 || s === 5 ? "gold2" : "gold";
}
/** The colour of a beard over the player's own skin: always that of the hair; undefined without one. */
export function beardColor(d) { if (!d.beard || d.race >= 3 || R.saiyan(d.race) && !d.mode && (d.state === 7 || d.state === 8)) return undefined; const f = hairForm(d); return f === "base" || f === "ss4" ? HAIR[d.hairColor] ?? "black" : f === "ss3" || f === "gold2" ? "gold" : f; }
export function eyeColor(d) {
	if (d.race >= 3 || R.saiyan(d.race) && !d.mode && (d.state === 7 || d.state === 8)) return undefined; if (d.mode === R.DESTROYER) return 0x9B30FF; if (d.mode === R.BEAST) return 0xE0201C; if (d.mode >= R.INSTINCT) return 13816530; if (d.mode > 0 || !(d.state > 0)) return undefined;
	if (!R.saiyan(d.race)) return R.god(d.race, d.state) ? 14943270 : undefined; return d.state === R.SSB ? R.rose(d) ? 11115418 : 0x2F7DFF : d.state === 15 ? R.rose(d) ? 9338493 : 23039 : d.state === 9 || d.state === 11 ? 14943270 : d.state === 14 ? 15976455 : d.state === 12 || d.state === 13 ? 13816530 : 2988684;
}
function eyeTick(p, s) { const d = s.trying ? { ...s.d, ...s.trying } : s.d, bc = beardColor(d), b = bc ? (d.beard - 1) * BEARDS.length + BEARDS.indexOf(bc) + 1 : 0; if (s.beardIs !== b) { s.beardIs = b; p.setProperty("dbc:beard", b); } const c = eyeColor(d), row = d.eyes ?? 0, v = c === undefined || row > 5 ? 0 : ((row & 1) * 3 + (row >> 1)) * EYES.length + EYES.indexOf(c) + 1; if (s.eyesAre === v) return; s.eyesAre = v; p.setProperty("dbc:eyes", v); }
const EYE_ROWS = ["Far apart (at the sides)", "Close together", "Far apart, a little lower", "Close together, a little lower", "Far apart, a little higher", "Close together, a little higher", "Leave my eyes alone"];
