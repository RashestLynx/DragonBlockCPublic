package dbcport.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonParser;
import dbcport.DbcPort;
import dbcport.Melee;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.client.rendering.v1.RenderStateDataKey;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;

/** The fighting moves (my wish): rows of punches and kicks, the stance, rushes, the block and the ways to be hit. The keys are written down once for both versions, in the Bedrock version's moves.py. */
public final class Moves {
	private Moves() {}
	/** What one frame shows: 0-2 right arm, 3-5 left arm, 6 twist of the chest, 7-9 right leg, 10-12 left leg, 13 head, 14 lean, 15 how much of it (0 to 1). */
	public static final RenderStateDataKey<float[]> MOVE = RenderStateDataKey.create(() -> "dbcport move");
	private record Move(float to, float len, float[][] keys) {}
	private static final Move[] ALL = load();
	private static final class Seen { int move, pose; float since = -99, up = -99, fists, last = -99;
		/** The fists go up and down in a few ticks; the body breathes meanwhile. */
		float[] stance(float t, boolean on) {
			float d = Math.clamp(t - last, 0F, 5F); last = t; fists = Math.clamp(fists + (on ? d / 4F : -d / 6F), 0F, 1F); if (fists <= 0) return null; float[] v = at(ALL[Melee.STANCE], 99F); float b = Mth.sin(t * 0.22F), q = Mth.sin(t * 0.22F + 1F);
			v[0] += 3F * b; v[3] += 3F * q; v[6] += 1.5F * b; v[7] += 1.2F * b; v[10] -= 1.2F * b; v[15] = fists * fists * (3 - 2 * fists); return v;
		}
	}
	private static final Map<UUID, Seen> SEEN = new HashMap<>();
	private static Move[] load() {
		try (var in = new InputStreamReader(Moves.class.getResourceAsStream("/assets/dbcport/moves.json"), StandardCharsets.UTF_8)) {
			JsonArray a = JsonParser.parseReader(in).getAsJsonArray(); Move[] out = new Move[a.size()];
			for (int i = 0; i < out.length; i++) { var o = a.get(i).getAsJsonObject(); JsonArray k = o.getAsJsonArray("keys"); float[][] f = new float[k.size()][]; for (int j = 0; j < f.length; j++) { JsonArray r = k.get(j).getAsJsonArray(); f[j] = new float[r.size()]; for (int n = 0; n < f[j].length; n++) f[j][n] = r.get(n).getAsFloat(); } out[i] = new Move(o.get("to").getAsFloat(), o.get("len").getAsFloat(), f); }
			return out;
		} catch (java.io.IOException e) { throw new java.io.UncheckedIOException(e); }
	}
	/** The move of this player at this moment, or null. */
	public static float[] now(Player p, float pt) {
		Seen s = seen(p.getUUID(), Melee.move(p)); float t = p.tickCount + pt; int m = Melee.move(p), pose = DbcPort.pose(p);
		if (s.since > t + 2 || s.up > t + 2) s.since = s.up = -99; // a new life starts to count again; a picture may well be a part of a tick behind the last one
		if (m != s.move) { s.move = m; s.since = t; } if (pose != s.pose) { if (pose == DbcPort.POSE_GUARD) s.up = t; s.pose = pose; }
		if (DbcPort.busy(pose)) { s.fists = 0; return null; } int k = m & 31; float age = Math.max(0, t - s.since); if (k == Melee.MEDITATE) return at(ALL[k], age);
		float[] stance = s.stance(t, pose == DbcPort.POSE_NONE && p.getMainHandItem().isEmpty() && !p.isPassenger() && !p.isSwimming() && !p.isFallFlying() && dbcport.Flight.mode(p) != dbcport.Flight.DASH && DbcPort.get(p).created() && (p == net.minecraft.client.Minecraft.getInstance().player && LockOn.holds() || Melee.ready(p) || age < 60 && blow(k)));
		if (k > 0 && k < ALL.length && age < (k == Melee.GUARD_HIT && pose == DbcPort.POSE_GUARD ? ALL[k].to : ALL[k].len)) return over(stance, at(ALL[k], age));
		return pose == DbcPort.POSE_GUARD ? at(ALL[Melee.GUARD], Math.max(0, t - s.up)) : stance;
	}
	/** The same for an opponent. */
	static float[] now(dbcport.Fighter e, float pt) {
		Seen s = seen(e.getUUID(), e.move()); float t = e.tickCount + pt; int m = e.move(), k = m & 31; if (s.since > t + 2) s.since = -99; if (m != s.move) { s.move = m; s.since = t; } float age = Math.max(0, t - s.since); Player me = net.minecraft.client.Minecraft.getInstance().player;
		float[] stance = s.stance(t, e.mode() == dbcport.Fighter.ENEMY && e.isAlive() && me != null && e.distanceToSqr(me) < 12 * 12); return k > 0 && k < ALL.length && age < ALL[k].len ? over(stance, at(ALL[k], age)) : stance;
	}
	private static Seen seen(UUID id, int move) { if (SEEN.size() > 256) SEEN.clear(); return SEEN.computeIfAbsent(id, k -> { Seen n = new Seen(); n.move = move; return n; }); }
	private static boolean blow(int k) { return k > 0 && k <= Melee.RUSH + 1 || k >= Melee.KICK && k <= Melee.SMASH; }
	/** How long ago the move of this one began, and which it is: {move, age}, or null when it is over. */
	static float[] running(net.minecraft.world.entity.LivingEntity e, float pt) { Seen s = SEEN.get(e.getUUID()); if (s == null) return null; int k = s.move & 31; float age = e.tickCount + pt - s.since; return k > 0 && k < ALL.length && age >= 0 && age < ALL[k].len + 4 ? new float[] {k, age} : null; }
	static float[] pose(int move, float age) { return at(ALL[move], Math.max(0, age)); }
	/** A move that fades goes over into the stance instead of the hanging arms. */
	private static float[] over(float[] stance, float[] move) { if (stance == null) return move; float w = move[15], out[] = new float[16]; for (int i = 0; i < 15; i++) out[i] = Mth.lerp(w, stance[i], move[i]); out[15] = Math.max(w, stance[15]); return out; }
	private static float[] at(Move m, float age) {
		float[] out = new float[16]; float[][] k = m.keys; int i = 0; while (i < k.length - 1 && k[i + 1][0] <= age) i++; float[] a = k[i], b = k[Math.min(i + 1, k.length - 1)]; float f = b[0] > a[0] ? Math.clamp((age - a[0]) / (b[0] - a[0]), 0F, 1F) : 0;
		for (int n = 0; n < 15; n++) out[n] = Mth.lerp(f, a[n + 1], b[n + 1]); out[15] = m.len == 0 || age <= m.to ? 1 : Math.max(0, 1 - (age - m.to) / (m.len - m.to)); return out;
	}
	/** Arms and chest turn as one, as the bones of the Bedrock version do; walking legs go on walking. */
	public static void show(float[] v, ModelPart head, ModelPart body, ModelPart right, ModelPart left, ModelPart rightLeg, ModelPart leftLeg, float walks) {
		float w = v[15], stand = w * (1 - walks), b = rad(v[6]); body.yRot = Mth.lerp(w, body.yRot, b); arm(right, v, 0, -5, b, w); arm(left, v, 3, 5, b, w); leg(rightLeg, v, 7, stand); leg(leftLeg, v, 10, stand); head.xRot += rad(v[13]) * w;
	}
	private static void arm(ModelPart p, float[] v, int at, float x, float twist, float w) {
		var e = new org.joml.Quaternionf().rotationY(twist).rotateZYX(rad(v[at + 2]), rad(v[at + 1]), rad(v[at])).getEulerAnglesZYX(new org.joml.Vector3f());
		p.xRot = Mth.rotLerpRad(w, p.xRot, e.x); p.yRot = Mth.rotLerpRad(w, p.yRot, e.y); p.zRot = Mth.rotLerpRad(w, p.zRot, e.z); p.x = Mth.lerp(w, p.x, (float) Math.cos(twist) * x); p.z = Mth.lerp(w, p.z, (float) -Math.sin(twist) * x);
	}
	private static void leg(ModelPart p, float[] v, int at, float w) { p.xRot = Mth.lerp(w, p.xRot, rad(v[at])); p.yRot = Mth.lerp(w, p.yRot, rad(v[at + 1])); p.zRot = Mth.lerp(w, p.zRot, rad(v[at + 2])); }
	private static float rad(float d) { return d * Mth.DEG_TO_RAD; }
}
