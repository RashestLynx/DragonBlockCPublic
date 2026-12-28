package dbcport.client;

import dbcport.KiProjectile;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** During a Ki clash the view cuts to the side: the point where the attacks meet in the middle, the player on the left, the opponent on the right (user's request). */
public final class ClashCamera {
	private ClashCamera() {}
	/** Where it stands and looks at the start and the end of this tick; null leaves the game's own camera alone. */
	public static Vec3 from, to, fromAt, toAt;
	/** True when only the other side had room, so the player is on the right. */
	static boolean mirrored; static String rival = "";
	private static CameraType before; private static Vec3 other;
	/** The player looks along the beam, so the arms point at the opponent whatever the angle; the mouse and the stick turn nothing now. */
	static void face(LocalPlayer p) { if (other == null) return; Vec3 v = other.subtract(p.getEyePosition()); if (v.lengthSqr() < 0.5) return; p.setYRot(p.getYRot() + net.minecraft.util.Mth.wrapDegrees((float) Math.toDegrees(Math.atan2(-v.x, v.z)) - p.getYRot())); p.setXRot((float) -Math.toDegrees(Math.atan2(v.y, Math.hypot(v.x, v.z)))); }

	static void tick(Minecraft mc, KiProjectile mine) {
		if (mine == null || mc.level == null || mc.player == null) { if (before != null) { mc.options.setCameraType(before); before = null; } from = to = fromAt = toAt = null; return; }
		LocalPlayer p = mc.player; Vec3 meet = mine.position(), a = p.getEyePosition(), b = null;
		for (KiProjectile k : mc.level.getEntitiesOfClass(KiProjectile.class, mine.getBoundingBox().inflate(3), k -> k != mine && k.clashing() >= 0 && k.getOwner() != p)) { b = k.origin(); if (k.getOwner() != null) rival = k.getOwner().getDisplayName().getString(); }
		other = b; if (b == null) b = meet.add(meet.subtract(a)); Vec3 mid = a.lerp(b, 0.5), heart = meet.lerp(mid, 0.7); Vec3 way = b.subtract(a), side = way.cross(new Vec3(0, 1, 0)); side = side.lengthSqr() < 0.01 ? new Vec3(1, 0, 0) : side.normalize(); way = way.normalize();
		// Far enough back for the one who stands farther from the middle
		double far = Math.clamp(Math.max(a.distanceTo(heart), b.distanceTo(heart)) * 0.9 / Math.tan(Math.toRadians(Math.clamp(mc.options.fov().get(), 40, 110) / 2.0)) * 0.85 * (1 + 0.7 * Math.abs(way.y)), 5, 40); // a steep beam needs more height
		// Neither fighter leaves the picture; the light itself moves with whoever is winning, a little above the middle
		meet = heart.add(0, -far * 0.09, 0); boolean cut = before == null; if (cut) { before = mc.options.getCameraType(); mc.options.setCameraType(CameraType.THIRD_PERSON_BACK); mirrored = room(p, meet, spot(meet, side, way, far)) < far * 0.7 && room(p, meet, spot(meet, side.scale(-1), way, far)) > room(p, meet, spot(meet, side, way, far)); }
		if (mirrored) side = side.scale(-1); Vec3 at = spot(meet, side, way, far); double free = room(p, meet, at); if (free < at.distanceTo(meet) - 0.1) at = meet.add(at.subtract(meet).normalize().scale(Math.max(2.5, free - 0.4)));
		from = cut ? at : to; fromAt = cut ? meet : toAt; to = cut ? at : from.lerp(at, 0.35); toAt = cut ? meet : fromAt.lerp(meet, 0.5);
	}
	private static Vec3 spot(Vec3 meet, Vec3 side, Vec3 way, double far) { return meet.add(side.scale(far)).add(way.scale(-far * 0.12)).add(0, far * 0.2, 0); }
	private static double room(LocalPlayer p, Vec3 meet, Vec3 at) { HitResult h = p.level().clip(new ClipContext(meet, at, ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, p)); return h.getType() == HitResult.Type.MISS ? at.distanceTo(meet) : h.getLocation().distanceTo(meet); }
}
