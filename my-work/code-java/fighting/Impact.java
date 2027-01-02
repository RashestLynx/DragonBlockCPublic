package dbcport.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dbcport.DbcPort;
import dbcport.Fighter;
import dbcport.Flight;
import dbcport.ImpactPayload;
import dbcport.Melee;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.client.rendering.v1.RenderStateDataKey;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelSubmitContext;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** What makes a blow heavy (my wish): the flash where it lands, a small shake, the trail behind a fist or a foot, and afterimages of whoever is too fast to see. */
public final class Impact {
	private Impact() {}
	/** An afterimage: how much of it is left, 0 to 1. */
	public static final RenderStateDataKey<Float> GHOST = RenderStateDataKey.create(() -> "dbcport ghost");
	private static final RenderType GLOW = RenderTypes.entityTranslucentEmissive(DbcPort.id("textures/entity/ki_ball.png"));
	/** Without light and shade: a face seen from behind would be dark otherwise. */
	private static final RenderType PLAIN = RenderTypes.eyes(DbcPort.id("textures/entity/white.png"));
	/** An afterimage is pure light, whatever the skin: a dark one would be only a shadow. */
	private static final net.minecraft.core.ClientAsset.ResourceTexture WHITE = new net.minecraft.core.ClientAsset.ResourceTexture(DbcPort.id("white"), DbcPort.id("textures/entity/white.png"));
	private record Flash(Vec3 at, double born, int power, int seed) {}
	private static final List<Flash> ALL = new ArrayList<>(); private static double shakeAt = -99; private static float shake; private static int flashes;
	/** For the test. */
	public static int seen() { return flashes; }
	private static double now(Minecraft mc, float pt) { return mc.level.getGameTime() + pt; }

	static void hit(Minecraft mc, ImpactPayload q) {
		if (mc.level == null || !(mc.level.getEntity(q.target()) instanceof LivingEntity e)) return; var by = mc.level.getEntity(q.by()); Vec3 mid = e.position().add(0, e.getBbHeight() * (q.power() == 0 ? 0.68 : 0.58), 0);
		if (by != null) { Vec3 v = by.position().subtract(e.position()); double d = Math.max(0.1, v.length()); mid = mid.add(v.scale(e.getBbWidth() * 0.6 / d)); }
		if (ALL.size() > 40) ALL.removeFirst(); double at = now(mc, 0) + (by instanceof Player ? q.power() == 2 ? 2 : 1.6 : 0); ALL.add(new Flash(mid, at, q.power(), flashes++)); // when the fist is there
		if (by == mc.player || e == mc.player) { shakeAt = at; shake = q.power() == 0 ? 0.035F : q.power() == 1 ? 0.13F : 0.16F; }
	}
	/** The camera trembles for a few ticks after a blow, no more than the game's own setting for damage allows. */
	public static Vec3 shaken(float pt) {
		Minecraft mc = Minecraft.getInstance(); if (mc.level == null || shake <= 0) return Vec3.ZERO; double t = now(mc, pt) - shakeAt, n = shake > 0.1F ? 7 : 3.5; if (t < 0 || t > n) return Vec3.ZERO;
		double k = shake * (1 - t / n) * (1 - t / n) * mc.options.damageTiltStrength().get(); return new Vec3(Math.sin(t * 4.1) * k, Math.sin(t * 5.3 + 1) * k, Math.cos(t * 4.7) * k);
	}

	// ---- afterimages ----
	private record Spot(Vec3 at, double tick) {}
	private static final Map<UUID, ArrayDeque<Spot>> WAYS = new HashMap<>(); private static final Map<UUID, Vec3> LAST = new HashMap<>(); // the game forgets the old place when one is moved at once
	/** Once a tick: where the fast ones are. */
	static void tick(Minecraft mc) {
		if (mc.level == null) { WAYS.clear(); LAST.clear(); ALL.clear(); shake = 0; return; } double t = now(mc, 0); ALL.removeIf(f -> t - f.born > 12 || f.born > t + 5); WAYS.values().removeIf(q -> { q.removeIf(s -> t - s.tick > 6 || s.tick > t); return q.isEmpty(); });
		for (Player p : mc.level.players()) {
			float[] r = Moves.running(p, 0); Vec3 at = p.position(), before = LAST.put(p.getUUID(), at), old = before == null ? at : before; double far = old.distanceTo(at); boolean jump = r != null && (int) r[0] >= Melee.KICK + 2 && (int) r[0] <= Melee.SMASH && far > 2.5 && far < 40, fast = r != null && ((int) r[0] == Melee.RUSH || (int) r[0] == Melee.RUSH + 1 || (int) r[0] == Melee.DODGE) && far > 0.25;
			if (!jump && !fast) continue; var q = WAYS.computeIfAbsent(p.getUUID(), k -> new ArrayDeque<>()); int n = jump ? 5 : 1; for (int i = 0; i < n; i++) { q.addLast(new Spot(old.lerp(at, i / (double) n), t)); if (q.size() > 5) q.removeFirst(); }
		}
	}
	private static boolean own(Minecraft mc, LivingEntity e) { return e == mc.getCameraEntity() && mc.options.getCameraType().isFirstPerson() && ClashCamera.from == null; }

	static void submit(LevelSubmitContext ctx) {
		Minecraft mc = Minecraft.getInstance(); if (mc.level == null) return; float pt = mc.getDeltaTracker().getGameTimeDeltaPartialTick(false); var view = ctx.levelState().cameraRenderState; Vec3 cam = view.pos; double t = now(mc, pt); PoseStack pose = ctx.poseStack(); SubmitNodeCollector out = ctx.submitNodeCollector();
		for (Flash f : ALL) { float age = (float) (t - f.born); if (age >= 0) { pose.pushPose(); Vec3 v = f.at.subtract(cam); pose.translate(v.x, v.y, v.z); pose.rotate(view.orientation); pose.translate(0, 0, 0.5F); flash(pose, out, f, age); pose.popPose(); } }
		for (Player p : mc.level.players()) {
			if (p.isInvisible() || p.isSpectator() || own(mc, p)) continue; trail(mc, pose, out, p, pt, cam); var way = WAYS.get(p.getUUID()); if (way == null) continue;
			for (Spot s : way) { float left = 1 - (float) (t - s.tick) / 6F; if (left <= 0.05F || s.at.distanceToSqr(p.getPosition(pt)) < 0.16) continue; if (!(mc.getEntityRenderDispatcher().extractEntity(p, pt) instanceof AvatarRenderState a)) break;
				a.setData(GHOST, left); a.isInvisible = true; a.isInvisibleToPlayer = false; a.nameTag = null; a.skin = net.minecraft.world.entity.player.PlayerSkin.insecure(WHITE, null, null, a.skin.model()); a.lightCoords = 0xF000F0; a.shadowPieces.clear(); mc.getEntityRenderDispatcher().submit(a, view, s.at.x - cam.x, s.at.y - cam.y, s.at.z - cam.z, pose, out); }
		}
		for (Fighter e : mc.level.getEntitiesOfClass(Fighter.class, new net.minecraft.world.phys.AABB(cam, cam).inflate(48))) trail(mc, pose, out, e, pt, cam);
	}

	/** A white star that bursts open, in gold for the heavy ones, and for those a ring that runs outwards. */
	private static void flash(PoseStack pose, SubmitNodeCollector out, Flash f, float age) {
		boolean big = f.power > 0; float life = big ? 8 : 4.5F; if (age >= life) return; float k = age / life, fade = 1 - k, open = 1 - (1 - k) * (1 - k), size = (big ? 1.5F : 0.62F) * (0.45F + 0.55F * open); int spikes = big ? 11 : 7, gold = big ? 0xFFC840 : 0xFFE9A0;
		float core = size * 0.62F * fade; int c = alpha(0xFFFFFF, 0.95F * fade), g = alpha(gold, 0.75F * fade), none = alpha(gold, 0);
		out.order(9).submitCustomGeometry(pose, GLOW, (p, v) -> { quad(v, p, g, core * 1.9F, 0F); quad(v, p, c, core, 0.01F); });
		for (int i = 0; i < spikes; i++) {
			float rnd = Mth.frac(Mth.sin(i * 12.99F + f.seed * 7.23F) * 437.58F), l = size * (0.7F + 0.75F * rnd), in = size * 0.9F * open * 0.5F, w = (big ? 0.085F : 0.05F) * fade * (0.6F + rnd); pose.pushPose(); pose.rotateDegrees(Axis.ZP, 360F * i / spikes + rnd * 24F + f.seed * 37F);
			out.order(10).submitCustomGeometry(pose, KiRenderer.SOLID, (p, v) -> { KiRenderer.vert(v, p, c, -w, in, 0.02F, 0, 0); KiRenderer.vert(v, p, c, w, in, 0.02F, 1, 0); KiRenderer.vert(v, p, none, w * 0.1F, in + l, 0.02F, 1, 1); KiRenderer.vert(v, p, none, -w * 0.1F, in + l, 0.02F, 0, 1); }); pose.popPose();
		}
		if (!big) return; float r = 0.3F + 2.1F * open, wide = 0.2F * fade; int edge = alpha(0xFFF4D0, 0.7F * fade), clear = alpha(0xFFF4D0, 0);
		out.order(8).submitCustomGeometry(pose, PLAIN, (p, v) -> { for (int i = 0; i < 28; i++) { float a = i * Mth.TWO_PI / 28, b = (i + 1) * Mth.TWO_PI / 28; KiRenderer.vert(v, p, clear, Mth.cos(a) * (r - wide), Mth.sin(a) * (r - wide), 0, 0, 0); KiRenderer.vert(v, p, clear, Mth.cos(b) * (r - wide), Mth.sin(b) * (r - wide), 0, 1, 0); KiRenderer.vert(v, p, edge, Mth.cos(b) * r, Mth.sin(b) * r, 0, 1, 1); KiRenderer.vert(v, p, edge, Mth.cos(a) * r, Mth.sin(a) * r, 0, 0, 1); } });
	}
	private static void quad(com.mojang.blaze3d.vertex.VertexConsumer v, PoseStack.Pose p, int c, float r, float z) { KiRenderer.vert(v, p, c, -r, -r, z, 0, 1); KiRenderer.vert(v, p, c, r, -r, z, 1, 1); KiRenderer.vert(v, p, c, r, r, z, 1, 0); KiRenderer.vert(v, p, c, -r, r, z, 0, 0); }
	private static int alpha(int rgb, float a) { return (int) (Math.clamp(a, 0F, 1F) * 255) << 24 | rgb; }

	// ---- the trail ----
	/** Which limb a move strikes with: 0 right arm, 3 left arm, 7 right leg, 10 left leg, -1 none. */
	private static int limb(int move) { return switch (move) { case 1, 3 -> 3; case 2, 4, 5, Melee.SMASH -> 0; case Melee.KICK, Melee.KICK + 1, Melee.KICK + 2 -> 7; default -> -1; }; }
	/** The way the hand or foot has just gone, worked out from the move itself, so it is the same at every frame rate. */
	private static void trail(Minecraft mc, PoseStack pose, SubmitNodeCollector out, LivingEntity e, float pt, Vec3 cam) {
		float[] r = Moves.running(e, pt); if (r == null) return; int move = (int) r[0], at = limb(move), n = 9; float age = r[1], step = 0.28F; if (at < 0 || age > 5.5F || age < 0.2F || e.distanceToSqr(cam) > 48 * 48) return;
		boolean player = e instanceof Player; float yaw = player && (e == mc.player && LockOn.holds() || Flight.mode((Player) e) != Flight.OFF) ? e.getViewYRot(pt) : Mth.rotLerp(pt, e.yBodyRotO, e.yBodyRot), tall = e.getBbHeight() / 1.8F; Vector3f[] tip = new Vector3f[n], in = new Vector3f[n];
		for (int i = 0; i < n; i++) { float[] v = Moves.pose(move, age - i * step); Matrix4f m = new Matrix4f().rotateY((180 - yaw - (player ? 0 : v[6] * FighterRenderer.TWIST)) * Mth.DEG_TO_RAD).rotateX(-v[14] * Mth.DEG_TO_RAD).scale(-tall, -tall, tall).translate(0, -1.5F, 0); boolean arm = at < 7; float side = at == 0 || at == 7 ? -1 : 1, tw = v[6] * Mth.DEG_TO_RAD * (player ? 1 : 1 - FighterRenderer.TWIST);
			if (arm) m.rotateY(player ? tw : 0).translate(side * 0.3125F, 0.125F, 0); else m.translate(side * 0.12F, 0.75F, 0); m.rotateZ(v[at + 2] * Mth.DEG_TO_RAD).rotateY(v[at + 1] * Mth.DEG_TO_RAD + (arm && !player ? tw : 0)).rotateX(v[at] * Mth.DEG_TO_RAD); tip[i] = m.transformPosition(new Vector3f(0, arm ? 0.66F : 0.76F, 0)); in[i] = m.transformPosition(new Vector3f(0, arm ? 0.42F : 0.46F, 0)); }
		Vec3 v = e.getPosition(pt).subtract(cam); pose.pushPose(); pose.translate(v.x, v.y, v.z); float fade = Math.clamp((5.5F - age) / 3F, 0F, 1F);
		out.order(7).submitCustomGeometry(pose, PLAIN, (p, c) -> { for (int i = 0; i < n - 1; i++) { if (age - (i + 1) * step < (at < 7 && move != Melee.SMASH ? 1.3F : 0)) break; int a = alpha(0xE8F6FF, 0.8F * fade * (1 - i / (n - 1F))), b = alpha(0xE8F6FF, 0.8F * fade * (1 - (i + 1) / (n - 1F))), a0 = a & 0xFFFFFF | (a >>> 26) << 24, b0 = b & 0xFFFFFF | (b >>> 26) << 24;
			for (int s = 0; s < 2; s++) { boolean back = s == 1; point(c, p, back ? in[i] : tip[i], back ? a0 : a); point(c, p, back ? tip[i] : in[i], back ? a : a0); point(c, p, back ? tip[i + 1] : in[i + 1], back ? b : b0); point(c, p, back ? in[i + 1] : tip[i + 1], back ? b0 : b); } } });
		pose.popPose();
	}
	private static void point(com.mojang.blaze3d.vertex.VertexConsumer v, PoseStack.Pose p, Vector3f q, int c) { KiRenderer.vert(v, p, c, q.x, q.y, q.z, 0, 0); }
}
