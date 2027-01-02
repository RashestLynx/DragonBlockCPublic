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
	public static final int RUSH = 6, GUARD = 8, GUARD_HIT = 9, BLAST = 10, DODGE = 12, INSTANT = 13, HURT = 14, MEDITATE = 15, KICK = 16, SMASH = 19, STANCE = 20, HURT_SIDE = 21, HURT_BELLY = 22, FLUNG = 23;
	/** The two rows, taking turns: one with kicks, one with the fists alone. */
	private static final int[][] ROWS = {{1, 2, KICK, KICK + 1, KICK + 2}, {1, 2, 3, 4, 5}};
	/** After the last blow of a row: ticks until the chase can begin and until it is too late, how often, how long both stand still at the blow that throws. */
	public static final int CHASE_FROM = 7, CHASE_TO = 28, CHASES = 2, STOP = 3;
	/** Which move a player shows, for everyone near: the lowest five bits; the rest only counts, so that the same move can start again. */
	private static final net.fabricmc.fabric.api.attachment.v1.AttachmentType<Integer> MOVE = net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry.create(DbcPort.id("move"), b -> b.syncWith(net.minecraft.network.codec.ByteBufCodecs.VAR_INT.cast(), net.fabricmc.fabric.api.attachment.v1.AttachmentSyncPredicate.all()));
	/** Whom this player can still chase: its id, and a counter below it; 0 nobody. */
	private static final net.fabricmc.fabric.api.attachment.v1.AttachmentType<Long> PREY = net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry.create(DbcPort.id("prey"), b -> b.syncWith(net.minecraft.network.codec.ByteBufCodecs.VAR_LONG.cast(), net.fabricmc.fabric.api.attachment.v1.AttachmentSyncPredicate.all()));
	/** Locked on to somebody: the fists are up, for everyone to see. */
	private static final net.fabricmc.fabric.api.attachment.v1.AttachmentType<Boolean> READY = net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry.create(DbcPort.id("ready"), b -> b.syncWith(net.minecraft.network.codec.ByteBufCodecs.BOOL.cast(), net.fabricmc.fabric.api.attachment.v1.AttachmentSyncPredicate.all()));
	public static long prey(net.minecraft.world.entity.player.Player p) { return p.getAttachedOrElse(PREY, 0L); }
	public static boolean ready(net.minecraft.world.entity.player.Player p) { return p.getAttachedOrElse(READY, false); }
	static void ready(ServerPlayer p, boolean on) { if (ready(p) != on) p.setAttached(READY, on); }
	static void init() {}
	public static int move(net.minecraft.world.entity.player.Player p) { return p.getAttachedOrElse(MOVE, 0); }
	public static void show(ServerPlayer p, int move) { if (DbcPort.busy(DbcPort.pose(p))) return; of(p).shown = p.tickCount; p.setAttached(MOVE, (move(p) >> 5) + 1 << 5 & 0xFFFE0 | move); }
	/** A Ki blast: thrown with the right and the left hand in turn. */
	static void blast(ServerPlayer p) { State s = of(p); s.palm = !s.palm; show(p, s.palm ? BLAST : BLAST + 1); }
	/** A blow that got through; it never cuts a move of one's own short. */
	static void hurt(ServerPlayer p) { State s = of(p); if (DbcPort.pose(p) != DbcPort.POSE_GUARD && (p.tickCount - s.shown > 8 || (move(p) & 31) == MEDITATE)) show(p, pain(p.getRandom())); }
	/** One of the three ways to take a blow. */
	static int pain(net.minecraft.util.RandomSource r) { int i = r.nextInt(3); return i == 0 ? HURT : i == 1 ? HURT_SIDE : HURT_BELLY; }
	/** Shown as long as one sits still. */
	static void meditate(ServerPlayer p, boolean on) { boolean now = (move(p) & 31) == MEDITATE; if (on && !now && p.tickCount - of(p).shown > 8) show(p, MEDITATE); else if (!on && now) p.setAttached(MOVE, (move(p) >> 5) + 1 << 5 & 0xFFFE0); }
	/** A blow into the air: left and right in turn. */
	static void swung(ServerPlayer p) { State s = of(p); if (!DbcPort.get(p).created() || !p.getMainHandItem().isEmpty() || p.tickCount - s.at < 4 || p.tickCount - s.swung < 3) return; s.swung = p.tickCount; s.left = !s.left; show(p, s.left ? 1 : 2); }
	private static final class State { UUID on; LivingEntity prey; int thrownAt = -99, chases, strike, row; int n, at = -99, vanished = -99, rushed = -99, swung = -99, shown = -99; boolean left, low, palm; }
	private static final Map<UUID, State> ALL = new HashMap<>();
	private static State of(ServerPlayer p) { State s = ALL.computeIfAbsent(p.getUUID(), k -> new State()); if (s.at > p.tickCount || s.vanished > p.tickCount || s.rushed > p.tickCount) ALL.put(p.getUUID(), s = new State()); return s; }
	static void stop(ServerPlayer p) { ALL.remove(p.getUUID()); THROWS.removeIf(t -> t.by == p); }
	public static int row(ServerPlayer p) { return of(p).n; }

	/** Whether the next punch at e is the last one of a row. */
	static boolean last(ServerPlayer p, LivingEntity e) { State s = of(p); return s.n == ROW - 1 && e.getUUID().equals(s.on) && p.tickCount - s.at <= PAUSE; }
	/** A punch has landed. */
	static void landed(ServerPlayer p, LivingEntity e) {
		State s = of(p); if (s.strike > 0) { boolean end = s.strike == CHASES; Vec3 to = e.position().subtract(p.position()); double d = Math.max(0.01, to.horizontalDistance()); impact(e, p, 2); DbcPort.sound(p, "punch3", 1F); p.sendOverlayMessage(Component.translatable("dbcport.chased"));
			if (e.isAlive() && e.getBbWidth() <= 2) THROWS.add(new Throw(e, p, end ? new Vec3(to.x / d * 0.7, -1.1, to.z / d * 0.7) : new Vec3(to.x / d * 1.5, 0.5, to.z / d * 1.5), STOP)); return; }
		s.n = e.getUUID().equals(s.on) && p.tickCount - s.at <= PAUSE ? s.n + 1 : 1; s.on = e.getUUID(); s.at = p.tickCount; if (s.n == 1) s.row++; if (p.getMainHandItem().isEmpty()) show(p, ROWS[s.row + 1 & 1][s.n - 1]); impact(e, p, s.n < ROW ? 0 : 1);
		boolean far2 = s.n == ROW && e.isAlive() && e.getBbWidth() <= 2 && able(p); if (s.n > 1) p.sendOverlayMessage(Component.translatable(far2 ? "dbcport.combo_chase" : "dbcport.combo", s.n)); if (s.n < ROW) { if (!(e instanceof ServerPlayer)) e.setDeltaMovement(e.getDeltaMovement().multiply(0.15, 0.3, 0.15)); return; } // stays within reach until the last one
		s.n = 0; if (!e.isAlive()) return; Vec3 v = e.position().subtract(p.position()); double far = Math.max(0.01, v.horizontalDistance()); DbcPort.sound(p, "punch3", 1F);
		if (e.getBbWidth() > 2) return; // giants stand firm
		THROWS.add(new Throw(e, p, new Vec3(v.x / far * 1.5, 0.45, v.z / far * 1.5), STOP)); if (far2) hunt(p, e, CHASES);
	}
	/** Both stand still for a moment at the blow, then the opponent flies. */
	private static final class Throw { final LivingEntity e; final ServerPlayer by; final Vec3 way; int wait; Throw(LivingEntity e, ServerPlayer by, Vec3 way, int wait) { this.e = e; this.by = by; this.way = way; this.wait = wait; if (e instanceof Fighter f) f.thrown(THROWN + wait); } }
	private static final java.util.List<Throw> THROWS = new java.util.ArrayList<>();
	private static void push(LivingEntity e, Vec3 v) { e.setDeltaMovement(v); if (e instanceof ServerPlayer q) q.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(q)); }
	/** Once a tick. */
	static void tick() {
		if (!THROWS.isEmpty()) for (var i = THROWS.iterator(); i.hasNext();) { Throw t = i.next(); if (!t.e.isAlive() || t.e.isRemoved()) { i.remove(); continue; } if (t.wait-- > 0) { t.e.setDeltaMovement(Vec3.ZERO); continue; } i.remove(); push(t.e, t.way); if (t.e instanceof Fighter f) f.show(FLUNG); else if (t.e instanceof ServerPlayer q) show(q, FLUNG); }
	}
	static void clear() { THROWS.clear(); ALL.clear(); }
	/** Tells everyone near to draw the flash of a blow. */
	static void impact(LivingEntity e, LivingEntity by, int power) {
		if (!(e.level() instanceof ServerLevel l)) return; ImpactPayload q = new ImpactPayload(e.getId(), by.getId(), power);
		for (ServerPlayer p : l.players()) if (p.distanceToSqr(e) < 64 * 64 && net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking.canSend(p, ImpactPayload.TYPE)) net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking.send(p, q);
	}
	private static void hunt(ServerPlayer p, LivingEntity e, int left) { State s = of(p); s.prey = e; s.chases = left; s.thrownAt = p.tickCount; p.setAttached(PREY, left < 1 ? 0L : (long) e.getId() << 8 | (prey(p) + 1 & 255)); }
	public static int chaseCost(PlayerData d) { return (int) (d.maxStamina() * 0.1F); }
	private static boolean able(ServerPlayer p) { PlayerData d = DbcPort.get(p); return d.created() && d.release > 0 && d.stamina >= chaseCost(d) && !p.isPassenger(); }
	/** My wish, as in Xenoverse: appears where the thrown opponent is flying to and strikes it back, the second time down into the ground. */
	static void chase(ServerPlayer p) {
		State s = of(p); LivingEntity e = s.prey; int age = p.tickCount - s.thrownAt; if (e == null || s.chases < 1 || age < CHASE_FROM - 2 || age > CHASE_TO + 6) return;
		if (!e.isAlive() || e.level() != p.level() || e.distanceTo(p) > 32 || !able(p) || DbcPort.busy(DbcPort.pose(p))) { hunt(p, e, 0); return; }
		ServerLevel l = p.level(); Vec3 old = p.position(), way = e.position().subtract(old).multiply(1, 0, 1); way = way.lengthSqr() < 0.01 ? Vec3.directionFromRotation(0, p.getYRot()) : way.normalize(); double w = 1.1 + e.getBbWidth() / 2; boolean there = false;
		for (Vec3 v : new Vec3[] {way, new Vec3(way.z, 0, -way.x), new Vec3(-way.z, 0, way.x), way.scale(-1)}) { for (double up = 0; up < 2 && !there; up += 0.5) {
			Vec3 to = e.position().add(v.scale(w)).add(0, up, 0); if (!l.noCollision(p, p.getBoundingBox().move(to.subtract(old)))) continue;
			Vec3 look = e.position().subtract(to); p.teleportTo(l, to.x, to.y, to.z, java.util.Set.of(), (float) Math.toDegrees(Math.atan2(-look.x, look.z)), 0F, true); there = true;
		} if (there) break; }
		if (!there) { hunt(p, e, 0); return; }
		PlayerData d = DbcPort.get(p).copy(); if (!p.isCreative()) { d.stamina -= chaseCost(d); DbcPort.set(p, d); }
		push(p, Vec3.ZERO); p.fallDistance = 0; p.setInvulnerableTime(10); THROWS.removeIf(t -> t.e == e); e.setDeltaMovement(Vec3.ZERO); DbcPort.sound(p, "instant", 0.7F); l.sendParticles(ParticleTypes.CLOUD, old.x, old.y + 1, old.z, 6, 0.2, 0.5, 0.2, 0.02);
		int left = s.chases - 1; s.strike = CHASES - left; show(p, s.strike == CHASES ? SMASH : KICK + 2); Combat.fresh(e); try { p.attack(e); } finally { s.strike = 0; } s.n = 0; hunt(p, e, e.isAlive() && e.getBbWidth() <= 2 ? left : 0);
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
