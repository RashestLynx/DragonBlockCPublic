// Holding the button that raises the power fills the Ki again, slower the worse the shape. Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.

/** Holding the button that raises the power also fills the Ki again: fast in good shape, slowly with little health and stamina left (Java: ActionPayload.RELEASE). */
function chargeKi(p, s) { const d = s.d, m = R.maxKi(d); if (d.ki >= m) return; d.ki = Math.min(m, d.ki + Math.max(1, Math.ceil(m * R.chargeShare(d)))); s.dirty = true; s.charged = system.currentTick; if (d.ki >= m) { sound(p, "powerup", 0.8); say(p, "ki_full"); } else say(p, "ki_charge", Math.trunc(100 * d.ki / m)); }
