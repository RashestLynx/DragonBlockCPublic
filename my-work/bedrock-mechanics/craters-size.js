// How wide the hole is: by damage, form and charge. Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.

/** How wide a hole an attack tears into the ground; the Java version has the same numbers in Crater.java. */
const WIDE_ = [1.1, 0.45, 0, 0.35, 0.65, 1.6, 0.3, 0, 1.15]; export const CRATER = 45, SUPER_SPIRIT = 59;
/** charge: 1 fully charged, up to 2 when it is held on. spirit: the Spirit Bombs, the widest of all. */
export function crater(type, bursts, damage, might = 1, charge = 1, spirit = false) {
	const w = spirit ? 2 : type === 1 && bursts ? 0.9 : WIDE_[type], held = charge <= 1 ? 0.55 + 0.45 * charge : 1 + 0.3 * (charge - 1);
	const r = Math.min(CRATER * Math.min(1, w / 2), w * (0.8 + 0.95 * Math.log10(1 + Math.max(0, damage)) ** 1.6) * might * held); return r < 0.8 ? 0 : r;
}
/** Wide holes are bowls: not as deep as they are wide. */
export const deep = r => r <= 10 ? 1 : 0.55 + 4.5 / r;
