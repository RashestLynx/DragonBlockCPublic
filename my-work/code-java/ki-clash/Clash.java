package dbcport;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Ki clashes (user's request, not in the original): two beams or great balls of opponents that meet lock together and push each other back.
 * Every press of a button pushes, as in the older fighting games: whoever presses faster wins, and the stronger attack has a small edge.
 */
public final class Clash {
	/** How long a clash lasts at most, in ticks; how close to one side it is decided. */
	public static final int LIMIT = 200; public static final double EDGE = 0.1;
	/** One press; what a fighter pushes per tick, as much as three and a half presses a second; the most the stronger attack adds per tick. */
	private static final double PRESS = 0.034, FOE = 0.0056, POWER = 0.0027;
	private static final int REST = 12; private static final double WEAK = 50;
	/** How often a fighter that knows a beam answers one; the tests set it. */
	public static double answers = 0.6;
	private static final List<Clash> ALL = new ArrayList<>(); private static final Map<UUID, Long> ENDED = new HashMap<>();
	final KiProjectile a, b; private final ServerLevel level; private final Vec3 feetA, feetB; private final int[] gap = new int[2]; private double at; private int age; private boolean over;
	/** What each side's attack would take from the other, as a share of its health: this, not the bare numbers, decides who has the edge. */
	private final double edge;

	private Clash(ServerLevel l, KiProjectile a, KiProjectile b) {
		level = l; this.a = a; this.b = b; feetA = a.getOwner().position(); feetB = b.getOwner().position(); Vec3 way = b.origin().subtract(a.origin()); Vec3 mid = a.position().add(b.position()).scale(0.5);
		at = Math.clamp(mid.subtract(a.origin()).dot(way) / way.lengthSqr(), 0.3, 0.7); edge = Math.clamp(Math.log(share(a, b.getOwner()) / share(b, a.getOwner())), -1.2, 1.2) * POWER;
	}
	private static double share(KiProjectile k, Entity on) { double full = on instanceof Fighter f ? f.fullHealth() : on instanceof ServerPlayer p && DbcPort.get(p).created() ? DbcPort.get(p).maxBody() : on instanceof LivingEntity v ? v.getMaxHealth() : 20; return Math.max(1.0E-6, k.damage() / Math.max(1, full)); }
	/** Beams, corkscrews and the great balls; not the small quick ones. */
	static boolean strong(KiProjectile k) { return (k.beam() || k.kind() == KiProjectile.BIG) && !k.special() && !k.loose(); }
	private static boolean foes(Entity a, Entity b) {
		if (a == null || b == null || a == b || a instanceof Fighter && b instanceof Fighter) return false;
		if (a instanceof ServerPlayer p && b instanceof ServerPlayer q) return p.canHarmPlayer(q) && !Groups.together(p, q.getUUID());
		Fighter f = a instanceof Fighter x ? x : b instanceof Fighter y ? y : null; return f != null && f.mode() == Fighter.ENEMY && !f.untouchable();
	}
	/** Called before a strong attack moves on. @return true when it met another and is locked now */
	static boolean meet(ServerLevel l, KiProjectile k, Vec3 from, Vec3 to) {
		if (!strong(k) || k.clash != null || k.getOwner() == null) return false;
		for (KiProjectile o : l.getEntitiesOfClass(KiProjectile.class, new AABB(from, to).inflate(k.size() + 2.2), o -> o != k && o.clash == null && !o.charging() && !o.ending() && !o.special() && foes(k.getOwner(), o.getOwner()))) {
			if (k.getDeltaMovement().normalize().dot(o.getDeltaMovement().normalize()) > -0.5) continue;
			if (!strong(o)) { l.sendParticles(ParticleTypes.CLOUD, o.getX(), o.getY(), o.getZ(), 6, 0.1, 0.1, 0.1, 0.03); o.discard(); continue; } // a beam swallows small shots
			if (k.origin().distanceTo(o.origin()) < 2.5) continue;
			// JRMCoreConfig "Ki Clash Destroy weaker one": fifty times weaker does not even slow the other one down
			double r = Math.max(1e-6, k.damage()) / Math.max(1e-6, o.damage()); if (r >= WEAK) { o.discard(); continue; } if (r <= 1 / WEAK) { k.discard(); return true; }
			Clash c = new Clash(l, k, o); k.clash = o.clash = c; ALL.add(c); c.begin(); return true;
		}
		return false;
	}
	private void begin() {
		for (KiProjectile k : List.of(a, b)) if (k.getOwner() instanceof Fighter f) f.stopCasting();
		DbcPort.soundAt(level, point(), "boom", 1F); level.sendParticles(ParticleTypes.EXPLOSION, point().x, point().y, point().z, 2, 0.3, 0.3, 0.3, 0); place(); for (KiProjectile q : List.of(a, b)) if (q.getOwner() instanceof ServerPlayer p) p.sendOverlayMessage(Component.empty()); // the name of the attack would lie over the bar
	}
	private Vec3 point() { return a.origin().lerp(b.origin(), at); }
	private void place() {
		// The attack stays at the hands of a fighter that was still walking when it let go
		for (KiProjectile k : List.of(a, b)) if (k.getOwner() instanceof Fighter f) { Vec3 way = (k == a ? b : a).origin().subtract(f.getEyePosition().add(0, -0.4, 0)); k.setOrigin(f.gun() > 0 ? DbcPort.muzzle(f.position(), way.normalize(), false) : f.getEyePosition().add(0, -0.4, 0).add(way.normalize().scale(f.reach()))); }
		Vec3 v = point(); a.lock(v, (float) at); b.lock(v, (float) (1 - at)); }
	static Clash of(Entity e) { for (Clash c : ALL) if (!c.over && (c.a.getOwner() == e || c.b.getOwner() == e)) return c; return null; }
	public static boolean in(Entity e) { return of(e) != null; }
	public double share(Entity e) { return a.getOwner() == e ? at : 1 - at; }
	public static double progress(Entity e) { Clash c = of(e); return c == null ? -1 : c.share(e); }

	/** An attack button. While two attacks push each other it pushes, and for a moment afterwards it does nothing, so nobody fires by accident. */
	static boolean press(ServerPlayer p, int action, int arg) {
		if (action != ActionPayload.BLAST && action != ActionPayload.WAVE && action != ActionPayload.PUSH) return false;
		Clash c = of(p); if (c == null) return action == ActionPayload.PUSH || (action == ActionPayload.BLAST || arg == 1) && p.level().getGameTime() - ENDED.getOrDefault(p.getUUID(), -99L) < REST;
		if (action != ActionPayload.WAVE || arg == 1) c.push(c.a.getOwner() == p ? 0 : 1); return true;
	}
	private void push(int side) { if (gap[side] > 0) return; gap[side] = 2; at += side == 0 ? PRESS : -PRESS; }
	/** Whoever is gone, dead or no longer where the attack began has let go. */
	private static boolean gone(KiProjectile k, Vec3 feet) { Entity o = k.getOwner(); return k.isRemoved() || o == null || !o.isAlive() || o.level() != k.level() || o.position().distanceTo(feet) > 5; }
	public static void tick() { for (Clash c : List.copyOf(ALL)) c.step(); ALL.removeIf(c -> c.over); }
	private void step() {
		boolean noA = gone(a, feetA), noB = gone(b, feetB); if (noA || noB) { end(noA && noB ? null : noA ? b : a); return; }
		age++; at += edge;
		for (int i = 0; i < 2; i++) { if (gap[i] > 0) gap[i]--; Entity o = (i == 0 ? a : b).getOwner(); if (o instanceof ServerPlayer p) DbcPort.keepFiring(p); else { double n = FOE * (0.75 + 0.5 * o.getRandom().nextDouble()); at += i == 0 ? n : -n; } }
		place(); Vec3 v = point();
		if (age % 2 == 0) level.sendParticles(ParticleTypes.ELECTRIC_SPARK, v.x, v.y, v.z, 10, 0.5, 0.5, 0.5, 0.6); if (age % 25 == 0) DbcPort.soundAt(level, v, "boom", 0.5F);
		if (at >= 1 - EDGE || at <= EDGE || age >= LIMIT) end(at >= 0.5 ? a : b);
	}
	private void end(KiProjectile winner) {
		over = true; for (KiProjectile k : List.of(a, b)) { if (k.getOwner() instanceof ServerPlayer p) { ENDED.put(p.getUUID(), level.getGameTime()); if (winner != null) p.sendOverlayMessage(Component.translatable(k == winner ? "dbcport.clash_won" : "dbcport.clash_lost")); } if (k != winner) k.discard(); }
		if (winner == null) return; Entity loser = (winner == a ? b : a).getOwner(); Vec3 v = point(); level.sendParticles(ParticleTypes.EXPLOSION, v.x, v.y, v.z, 3, 0.4, 0.4, 0.4, 0); DbcPort.soundAt(level, v, "boom", 1.2F);
		if (loser instanceof Fighter f && f.isAlive()) Fighter.hold(f, 25, false); winner.breakThrough(loser == null || loser.isRemoved() ? null : loser.getBoundingBox().getCenter());
	}
	/** A fighter that sees a strong attack coming and knows one itself lets go of it at once. */
	static void coming(ServerPlayer p, KiProjectile k) {
		if (!strong(k)) return; Vec3 way = k.getDeltaMovement().normalize();
		for (Fighter f : Fighter.all(p)) if (f.mode() == Fighter.ENEMY && !f.untouchable() && f.distanceTo(p) > 4.5 && f.distanceTo(p) < 48 && f.getBoundingBox().getCenter().subtract(k.position()).normalize().dot(way) > 0.96 && f.hasLineOfSight(p) && f.getRandom().nextDouble() < answers && f.answer(p)) return;
	}
	static void clear() { ALL.clear(); ENDED.clear(); }
}
