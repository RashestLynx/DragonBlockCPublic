package dbcport;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** Not in the original (my wish, a faster fight): punches in a row end in a blow that throws the opponent, a rush to whoever is locked on, and vanishing from a punch by a guard at the last moment. The Bedrock version has the same numbers. */
public final class Melee {
	private Melee() {}
	/** Punches until the last one of a row, ticks between them, how much harder the last one is, ticks a thrown opponent does nothing. */
	public static final int ROW = 5, PAUSE = 25, THROWN = 14; public static final float LAST = 1.5F;
	/** Ticks before a punch in which the guard must go up, and ticks until the next vanishing. */
	public static final int VANISH = 6, AGAIN = 40;
	/** A rush reaches from here to there. */
	public static final double NEAR = 3.2, FAR = 10;
	/** The moves as moves.py lists them: 1 to 5 the punches of a row, then two rushes, the block and a hit on the block. */
	public static final int RUSH = 6, GUARD = 8, GUARD_HIT = 9, BLAST = 10, DODGE = 12, INSTANT = 13, HURT = 14, MEDITATE = 15;
	/** Which move a player shows, for everyone near: the lowest four bits; the rest only counts, so that the same move can start again. */
	private static final net.fabricmc.fabric.api.attachment.v1.AttachmentType<Integer> MOVE = net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry.create(DbcPort.id("move"), b -> b.syncWith(net.minecraft.network.codec.ByteBufCodecs.VAR_INT.cast(), net.fabricmc.fabric.api.attachment.v1.AttachmentSyncPredicate.all()));
	static void init() {}
	public static int move(net.minecraft.world.entity.player.Player p) { return p.getAttachedOrElse(MOVE, 0); }
	public static void show(ServerPlayer p, int move) { if (DbcPort.busy(DbcPort.pose(p))) return; of(p).shown = p.tickCount; p.setAttached(MOVE, (move(p) >> 4) + 1 << 4 & 0xFFFF0 | move); }
	/** A Ki blast: thrown with the right and the left hand in turn. */
	static void blast(ServerPlayer p) { State s = of(p); s.palm = !s.palm; show(p, s.palm ? BLAST : BLAST + 1); }
	/** A blow that got through; it never cuts a move of one's own short. */
	static void hurt(ServerPlayer p) { State s = of(p); if (DbcPort.pose(p) != DbcPort.POSE_GUARD && (p.tickCount - s.shown > 8 || (move(p) & 15) == MEDITATE)) show(p, HURT); }
	/** Shown as long as one sits still. */
	static void meditate(ServerPlayer p, boolean on) { boolean now = (move(p) & 15) == MEDITATE; if (on && !now && p.tickCount - of(p).shown > 8) show(p, MEDITATE); else if (!on && now) p.setAttached(MOVE, (move(p) >> 4) + 1 << 4 & 0xFFFF0); }
	/** A blow into the air: left and right in turn. */
	static void swung(ServerPlayer p) { State s = of(p); if (!DbcPort.get(p).created() || !p.getMainHandItem().isEmpty() || p.tickCount - s.at < 4 || p.tickCount - s.swung < 3) return; s.swung = p.tickCount; s.left = !s.left; show(p, s.left ? 1 : 2); }
	private static final class State { UUID on; int n, at = -99, vanished = -99, rushed = -99, swung = -99, shown = -99; boolean left, low, palm; }
	private static final Map<UUID, State> ALL = new HashMap<>();
	private static State of(ServerPlayer p) { State s = ALL.computeIfAbsent(p.getUUID(), k -> new State()); if (s.at > p.tickCount || s.vanished > p.tickCount || s.rushed > p.tickCount) ALL.put(p.getUUID(), s = new State()); return s; }
	static void stop(ServerPlayer p) { ALL.remove(p.getUUID()); }
	public static int row(ServerPlayer p) { return of(p).n; }

	/** Whether the next punch at e is the last one of a row. */
	static boolean last(ServerPlayer p, LivingEntity e) { State s = of(p); return s.n == ROW - 1 && e.getUUID().equals(s.on) && p.tickCount - s.at <= PAUSE; }
	/** A punch has landed. */
	static void landed(ServerPlayer p, LivingEntity e) {
		State s = of(p); s.n = e.getUUID().equals(s.on) && p.tickCount - s.at <= PAUSE ? s.n + 1 : 1; s.on = e.getUUID(); s.at = p.tickCount; if (p.getMainHandItem().isEmpty()) show(p, s.n);
		if (s.n > 1) p.sendOverlayMessage(Component.translatable("dbcport.combo", s.n)); if (s.n < ROW) { if (!(e instanceof ServerPlayer)) e.setDeltaMovement(e.getDeltaMovement().multiply(0.15, 0.3, 0.15)); return; } // stays within reach until the last one
		s.n = 0; if (!e.isAlive()) return; Vec3 v = e.position().subtract(p.position()); double far = Math.max(0.01, v.horizontalDistance());
		p.level().sendParticles(ParticleTypes.EXPLOSION, e.getX(), e.getY() + e.getBbHeight() / 2, e.getZ(), 2, 0.2, 0.2, 0.2, 0); DbcPort.sound(p, "punch3", 1F);
		if (e.getBbWidth() > 2) return; // giants stand firm
		e.setDeltaMovement(v.x / far * 1.5, 0.45, v.z / far * 1.5); if (e instanceof ServerPlayer q) q.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(q)); if (e instanceof Fighter f) f.thrown(THROWN);
	}
	/** The client moves; here is the price: a twentieth of the Stamina. */
	static void rush(ServerPlayer p) {
		State s = of(p); PlayerData d = DbcPort.get(p).copy(); if (!d.created() || d.release < 1 || p.tickCount - s.rushed < 15) return; s.rushed = p.tickCount; int cost = rushCost(d); if (d.stamina < cost) return;
		if (!p.isCreative()) { d.stamina -= cost; DbcPort.set(p, d); } DbcPort.sound(p, "dodge", 0.7F); s.low = !s.low; show(p, s.low ? RUSH : RUSH + 1);
	}
	public static int rushCost(PlayerData d) { return (int) (d.maxStamina() * 0.05F); }
	/** Behind the attacker instead of being hit, for a tenth of the Stamina. */
	static boolean vanish(ServerPlayer p, LivingEntity e) {
		State s = of(p); PlayerData d = DbcPort.get(p).copy(); int cost = (int) (d.maxStamina() * 0.1F); if (e == p || !DbcPort.justGuarded(p) || d.release < 1 || d.stamina < cost || p.tickCount - s.vanished < AGAIN) return false;
		Vec3 old = p.position(); if (!behind(p, e)) return false; s.vanished = p.tickCount; if (!p.isCreative()) { d.stamina -= cost; DbcPort.set(p, d); }
		p.level().sendParticles(ParticleTypes.CLOUD, old.x, old.y + 1, old.z, 8, 0.2, 0.5, 0.2, 0.02); p.setInvulnerableTime(20); DbcPort.sound(p, "instant", 0.7F); return true;
	}
	/** Puts the player at e's back, looking at it; beside it or in front where there is no room. */
	static boolean behind(ServerPlayer p, LivingEntity e) {
		ServerLevel l = p.level(); Vec3 back = Vec3.directionFromRotation(0, e.getYRot()).scale(-(1 + e.getBbWidth()));
		for (Vec3 v : new Vec3[] {back, new Vec3(back.z, 0, -back.x), new Vec3(-back.z, 0, back.x), back.scale(-1)}) for (int up = 0; up < 2; up++) {
			Vec3 to = e.position().add(v).add(0, up, 0); if (!l.noCollision(p, p.getBoundingBox().move(to.subtract(p.position())))) continue;
			Vec3 look = e.position().subtract(to); p.teleportTo(l, to.x, to.y, to.z, java.util.Set.of(), (float) Math.toDegrees(Math.atan2(-look.x, look.z)), 0F, true); return true;
		}
		return false;
	}
}
