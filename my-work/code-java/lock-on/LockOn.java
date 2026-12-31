package dbcport.client;

import dbcport.Fighter;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

/** Lock on to an opponent (my wish): the view stays on it, a flick of the right stick takes the next one, and when it falls the next opponent is taken by itself. */
public final class LockOn {
	private LockOn() {}
	/** How far it reaches without Ki Sense, and what every level of it adds. */
	private static final double REACH = 40, SENSE = 6;
	private static Entity target; private static int hidden, since; private static boolean armed = true;

	public static Entity target() { return target; }
	/** While locked on, the opponent has the view: the mouse does not turn it away. */
	public static boolean holds() { return target != null; }
	static void clear() { target = null; hidden = 0; }
	/** The lock button: takes whoever is nearest to the middle of the view, or lets go. */
	static void press(LocalPlayer p, int sense) {
		if (target != null) { clear(); return; }
		take(find(p, REACH + SENSE * sense, 0, null)); if (target == null) p.sendOverlayMessage(Component.translatable("dbcport.lock_none"));
	}
	private static void take(Entity e) { target = e; hidden = since = 0; }

	/** Once a tick. @return the opponent, or null */
	static Entity tick(LocalPlayer p, int sense, boolean aim) {
		if (target == null) { armed = true; return null; }
		double reach = REACH + SENSE * sense; since++;
		if (target.level() != p.level()) { clear(); return null; }
		if (!target.isAlive()) { boolean go = foe(target); clear(); if (go) take(around(p, 30)); if (target == null) return null; }
		hidden = p.hasLineOfSight(target) ? 0 : hidden + 1; if (hidden > 60 || target.distanceTo(p) > reach + 12) { clear(); return null; }
		float x = Pad.lookX(); if (Math.abs(x) < 0.3F) armed = true; else if (armed && Math.abs(x) > 0.65F) { armed = false; Entity e = find(p, reach, x > 0 ? 1 : -1, target); if (e != null) take(e); }
		if (aim) {
			Vec3 v = target.getBoundingBox().getCenter().subtract(p.getEyePosition()); if (v.horizontalDistanceSqr() < 0.04) return target; // straight above or below: do not spin
			float yaw = yaw(v), pitch = (float) -Math.toDegrees(Math.atan2(v.y, v.horizontalDistance())); float k = since < 4 ? 0.5F : 1F; // turns there in a moment and then stays on it exactly
			p.setYRot(p.getYRot() + Mth.wrapDegrees(yaw - p.getYRot()) * k); p.setXRot(p.getXRot() + (pitch - p.getXRot()) * k); p.setYHeadRot(p.getYRot()); p.setYBodyRot(p.getYRot()); // the whole body, not only the eyes
		}
		return target;
	}
	private static float yaw(Vec3 v) { return (float) Math.toDegrees(Math.atan2(-v.x, v.z)); }
	private static boolean foe(Entity e) { return e instanceof Fighter f ? f.mode() == Fighter.ENEMY : e instanceof Enemy; }
	/** Friends, masters and townspeople are no targets. */
	private static boolean fits(Entity e) { return e instanceof LivingEntity && e.isAlive() && !e.isInvisible() && !e.isSpectator() && (!(e instanceof Fighter f) || f.mode() == Fighter.ENEMY || f.mode() == Fighter.SPAR); }
	/** side 0: whoever is nearest to the middle of the view, opponents before animals; -1 or 1: the next one to the left or right. */
	private static Entity find(LocalPlayer p, double reach, int side, Entity not) {
		Vec3 eye = p.getEyePosition(), dir = p.getLookAngle(); Entity best = null; double least = Double.MAX_VALUE;
		for (Entity e : p.level().getEntities(p, p.getBoundingBox().inflate(reach), LockOn::fits)) {
			Vec3 v = e.getBoundingBox().getCenter().subtract(eye); double far = v.length(), c = far < 0.01 ? 1 : v.scale(1 / far).dot(dir), s; if (e == not || far > reach) continue;
			if (side == 0) { if (c < 0.8) continue; s = (1 - c) * 3 + far / reach * 0.4 - (foe(e) ? 0.3 : 0); }
			else { float turn = Mth.wrapDegrees(yaw(v) - p.getYRot()) * side; if (turn < 0.5F || turn > 110 || !foe(e) && foe(not)) continue; s = turn + far / reach * 10; }
			if (s < least && p.hasLineOfSight(e)) { least = s; best = e; }
		}
		return best;
	}
	/** The nearest opponent on any side. */
	private static Entity around(LocalPlayer p, double reach) {
		Entity best = null; double least = reach; for (Entity e : p.level().getEntities(p, p.getBoundingBox().inflate(reach), e -> fits(e) && foe(e))) { double d = e.distanceTo(p); if (d < least && p.hasLineOfSight(e)) { least = d; best = e; } } return best;
	}

	/** Seen from behind, the own head would hide the opponent: the camera steps to the right, up and back a little (so the whole body is in the picture, too), as far as the walls allow. Null leaves it where it is. */
	public static Vec3 shoulder(Vec3 cam) {
		Minecraft mc = Minecraft.getInstance(); LocalPlayer p = mc.player; if (target == null || p == null || mc.options.getCameraType() != net.minecraft.client.CameraType.THIRD_PERSON_BACK) return null;
		double a = Math.toRadians(p.getYRot()); Vec3 to = cam.add(p.getViewVector(1F).scale(-1.2)).add(-Math.cos(a) * 1.4, 0.35, -Math.sin(a) * 1.4); var hit = p.level().clip(new net.minecraft.world.level.ClipContext(cam, to, net.minecraft.world.level.ClipContext.Block.VISUAL, net.minecraft.world.level.ClipContext.Fluid.NONE, p));
		return hit.getType() == net.minecraft.world.phys.HitResult.Type.MISS ? to : cam.lerp(hit.getLocation(), 0.7);
	}

	/** Four corners around the opponent that close in when it is taken and go from gold to red as it weakens; below it how far away it is. */
	static void hud(GuiGraphicsExtractor g, Minecraft mc, float part) {
		if (target == null || !target.isAlive() || mc.player == null || SkillControl.clash >= 0) return; float partial = mc.getDeltaTracker().getGameTimeDeltaPartialTick(true);
		Vec3 feet = target.getPosition(partial), mid = feet.add(0, target.getBbHeight() / 2, 0), cam = mc.gameRenderer.mainCamera().position(); if (mid.subtract(cam).dot(mc.player.getViewVector(partial)) <= 0 && mc.options.getCameraType() != net.minecraft.client.CameraType.THIRD_PERSON_FRONT) return;
		int w = mc.getWindow().getGuiScaledWidth(), h = mc.getWindow().getGuiScaledHeight(); Vec3 c = mc.gameRenderer.projectPointToScreen(mid), t = mc.gameRenderer.projectPointToScreen(feet.add(0, target.getBbHeight(), 0));
		int x = (int) ((c.x + 1) / 2 * w), y = (int) ((1 - c.y) / 2 * h), r = Math.max(9, Math.min(h / 3, (int) (Math.abs(t.y - c.y) / 2 * h) + 4 + Math.max(0, 14 - since * 3))), n = Math.max(4, r / 3);
		int red = 0xFF000000 | 0xFF0000 | (int) (Math.max(0F, Math.min(1F, part)) * 0xC8) << 8 | 0x30;
		for (int sx = -1; sx <= 1; sx += 2) for (int sy = -1; sy <= 1; sy += 2) { int px = x + sx * r, py = y + sy * r; bar(g, px, py, px - sx * n, py + sy * 2, red); bar(g, px, py, px + sx * 2, py - sy * n, red); }
		String s = (int) mc.player.distanceTo(target) + " m"; g.centeredText(mc.font, s, x, y + r + 5, 0xFFFFFFFF);
	}
	private static void bar(GuiGraphicsExtractor g, int x0, int y0, int x1, int y1, int rgb) { int a = Math.min(x0, x1), b = Math.min(y0, y1), c = Math.max(x0, x1), d = Math.max(y0, y1); g.fill(a - 1, b - 1, c + 1, d + 1, 0xA0000000); g.fill(a, b, c, d, rgb); }
}
