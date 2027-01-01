// LT and the buttons, as far as an add-on can learn of them. Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.

/** LT held, laid out after the Xenoverse games and Java's Pad.java (my wish): a bare hand holds an item nobody sees, because an add-on only learns of LT from an item in use. LT shows the transformations first; D-pad down turns to the attacks and back, LB there from Super to Ultimate Attacks, and the page is remembered. A, B, X and RB are the four places (Y always opens the bag); one press and the whole move runs by itself. LT twice opens the rest. */
const GRIP = "dbc:ctl_pad", padOn = s => hands(s) && !s.d.noPad, isGrip = id => id === GRIP || !!id && id.startsWith("dbc:") && id !== "dbc:power_pole" && weapon(id);
const gripped = s => padOn(s) && (!!s.grip || system.currentTick < (s.linger ?? -99) || system.currentTick - (s.gripEnd ?? -99) <= 2);
function gripStart(p, s) { const now = system.currentTick; if (s.grip) return; s.page ??= 2; s.grip = { t: now, used: now - (s.slotAt ?? -99) < 12 }; }
function gripStop(p, s) {
	const g = s.grip, now = system.currentTick; if (!g) return; s.grip = null; s.gripEnd = now; 
	if (g.used || now - g.t > 7) { s.gripTap = -99; return; } if (now - (s.gripTap ?? -99) < 12) { s.gripTap = -99; quickMenu(p).catch(e => console.warn("[dbc] quick menu: " + e)); } else s.gripTap = now;
}
/** X (F on a keyboard) puts what is in the hand into the other hand, and D-pad down (Q) drops it. With the unseen item in the hand they are buttons: X locks on and lets go, LT + X is Kaioken, LT + D-pad down goes back to normal. */
const ltHeld = (s, now) => !!s.grip || now < (s.linger ?? -99) || now - (s.gripEnd ?? -99) <= 4;
function ltUsed(p, s) { if (s.grip) s.grip.used = true; s.gripTap = -99; }
/** Turning the page takes the item out of use for a moment, so the page stays for three seconds. */
function flip(s, n) { s.page = n; s.linger = system.currentTick + 60; }
/** The eight chosen attacks, four Super and four Ultimate; a place without a choice takes the next one the player owns (Pad.order). */
function eight(d) { const rest = Array.from({ length: R.COUNT }, (_, i) => i).filter(i => i !== 1 && R.owns(d, i)), o = Array.from({ length: 8 }, (_, i) => { const k = rest.indexOf(d.eight?.[i] ?? -1); return k < 0 ? -1 : rest.splice(k, 1)[0]; }); for (let i = 0; i < 8 && rest.length; i++) if (o[i] < 0) o[i] = rest.shift(); return o; }
/** One of the four places while LT is held: 0 A, 1 B, 2 X, 3 RB. */
function padPress(p, s, k) {
	ltUsed(p, s); s.linger = -99; if (s.hold || dead(s) || s.game || s.inside) return; if (s.page === 2) { if (k === 0) transform(p, s); else if (k === 1) powerDown(p, s); else if (k === 2) kaioken(p, s); return; }
	const d = s.d, n = eight(d)[(s.page === 1 ? 4 : 0) + k]; if (n < 0) { s.msg = "No attack on this button yet"; s.msgUntil = system.currentTick + 50; return; } if (d.tech !== n) { d.tech = n; s.dirty = true; } startHold(p, s, "ki", false); if (s.hold) Object.assign(s.hold, { hands: true, run: true });
}

const KEYS = ["Space", "Shift", "F", "Wheel", "Wheel back", "Q", "Right click"], PADS = [["A", "B", "X", "RB", "LB", "D-pad down", "LT"], ["Cross", "Circle", "Square", "R1", "L1", "D-pad down", "L2"], ["A", "B", "Y", "R", "L", "D-pad down", "ZL"]], PAD_KINDS = ["Xbox", "PlayStation", "Switch"];
/** The game does not tell an add-on which controller it is, so the player says it once: 0 Xbox, 1 PlayStation, 2 Switch. */
const padKind = p => session(p).d?.pads ?? S.get(p.id)?.pads ?? 0, buttons = p => onPad(p) ? PADS[padKind(p)] : KEYS;
/** A text written with the names of an Xbox controller, in the names of the player's own; letters: A, B and X too, where they are no words. */
function named(p, t, letters = false) { const k = padKind(p); if (!k) return t; const n = k === 1 ? ["\u2715", "\u25CB", "\u25A1", ...PADS[1].slice(3)] : PADS[2], o = PADS[0]; return t.replace(letters ? /(?<=^|[^A-Za-z0-9]|§.)(LT|RB|LB|A|B|X)(?![A-Za-z0-9])/g : /(?<=^|[^A-Za-z0-9]|§.)(LT|RB|LB)(?![A-Za-z0-9])/g, w => n[o.indexOf(w)]); }
async function padKindMenu(p) { const s = session(p), r = await ask(p, new ActionFormData().title("Your controller").body("Which controller do you play with? Its button names are shown everywhere."), PAD_KINDS.map(n => `${n}\n${n === "PlayStation" ? "\u2715 \u25CB \u25A1 L2 R1" : n === "Switch" ? "A B Y ZL R" : "A B X LT RB"}`)); if (r < 0) return; s.pads = r; if (s.d) { s.d.pads = r; s.dirty = true; } }

/** Every tick: the unseen item goes to whichever empty slot is chosen, and nowhere else. */
function gripTick(p, s, now) {
	const c = p.getComponent("minecraft:inventory").container, at = p.selectedSlotIndex, on = padOn(s) && !dead(s);
	if (on ? s.gripAt !== at || now % 20 === 9 : s.gripAt !== undefined || now % 100 === 9) { for (let i = 0; i < c.size; i++) if ((i !== at || !on) && c.getItem(i)?.typeId === GRIP) c.setItem(i, undefined); s.gripAt = on ? at : undefined; }
	if (on && now % 2 === 0 && !c.getItem(at)) { const i = new ItemStack(GRIP, 1); i.keepOnDeath = true; c.setItem(at, i); } // not locked to its slot: a locked item can neither change hands nor be dropped, and those two are buttons here
	if (s.grip && !isGrip(held(p)?.typeId)) { s.grip = null; s.gripEnd = now; }
	const still = on && (!!s.grip || now < (s.linger ?? -99)); if (s.noHop !== still) { p.inputPermissions.setPermissionCategory(InputPermissionCategory.Jump, !still); s.noHop = still; } // LT and A is a button of its own: no hop, as in Java
	if (s.gripRun) { if (!s.grip && now - s.slotAt > 10) s.gripRun = 0; else if (s.grip && now - s.slotAt > 10 && now % 4 === 0) release(p, s, 5 * s.gripRun); }
}
