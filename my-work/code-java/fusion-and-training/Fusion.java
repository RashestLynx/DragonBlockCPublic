package dbcport;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;

/**
 * Fusion as the manga and the anime show it, which the user asked for instead of the original mod's rules (see docs/MIGRATION_STATUS.md for the sources).
 * The Metamoran dance: two fighters of equal power, thirty minutes, an hour of rest, a weak fat or skinny body when it goes wrong.
 * The Potara: any two fighters, one hour. A Namekian takes in another one for good.
 * One player steers; the other watches through their eyes. The masters who can fight may be partners too, so it also works alone.
 */
public final class Fusion {
	private Fusion() {}
	public static final int NONE = 0, DANCE = 1, POTARA = 2, FAT = 3, SKINNY = 4;
	public static final int DANCE_TICKS = 72, MINUTE = 1200;
	/** Both strengths together, twice over ("multiplied several-fold"). Fat and skinny: far weaker than either alone. */
	static final double POWER = 2, FAILED = 0.4;
	/** What each of the two Namekians adds for good. Not a number from any source. */
	static final double TAKEN_IN = 0.15;
	/** Masters who know the dance, or would put on an earring. */
	static final Set<String> PARTNERS = Set.of("gokumaster", "mastervegeta", "gohanmaster", "trunksfuturemaster", "masterpiccolo");
	private static final Map<String, String> SHORT = Map.of("gokumaster", "Goku", "mastervegeta", "Vegeta", "gohanmaster", "Gohan", "trunksfuturemaster", "Trunks", "masterpiccolo", "Piccolo");
	private record Offer(UUID from, boolean potara, long until) {}
	private static final class Dance { ServerPlayer host, guest; Fighter master; Vec3 from; int left = DANCE_TICKS; }
	private static final Map<UUID, Offer> OFFERS = new HashMap<>();
	private static final Map<UUID, Dance> DANCES = new HashMap<>();
	private static final Map<UUID, Long> SURE = new HashMap<>();
	/** For tests: 1 the dance always works, 0 never, -1 by chance. */
	static int luck = -1;

	/** Kept on the partner, and saved: whose eyes they look through, and how they played before. */
	public record Inside(String host, int mode) { static final Codec<Inside> CODEC = RecordCodecBuilder.create(i -> i.group(Codec.STRING.fieldOf("host").forGetter(Inside::host), Codec.INT.fieldOf("game_mode").forGetter(Inside::mode)).apply(i, Inside::new)); }
	public static final AttachmentType<Inside> INSIDE = AttachmentRegistry.create(DbcPort.id("fused_into"), b -> b.persistent(Inside.CODEC));
	static void init() {}

	private static void say(ServerPlayer p, String k, Object... a) { p.sendOverlayMessage(Component.translatable(k, a)); }
	public static boolean failed(PlayerData d) { return d.fuse == FAT || d.fuse == SKINNY; }
	static float bulk(PlayerData d) { return d.fuse == FAT ? 1.65F : d.fuse == SKINNY ? 0.7F : 1F; }
	public static boolean inside(ServerPlayer p) { return p.hasAttached(INSIDE); }

	/** The fusion key: asks whoever is looked at, answers an offer, or, while fused, separates on the second press. */
	static void request(ServerPlayer p, int id) {
		PlayerData d = DbcPort.get(p); long now = p.level().getServer().getTickCount();
		if (d.fuse > 0) { Long t = SURE.remove(p.getUUID()); if (t != null && now - t < 80) end(p, "dbcport.fuse_split"); else { SURE.put(p.getUUID(), now); say(p, "dbcport.fuse_sure"); } return; }
		if (DANCES.containsKey(p.getUUID())) return;
		boolean potara = p.getMainHandItem().is(Gear.ALL.get("potara")) || p.getOffhandItem().is(Gear.ALL.get("potara"));
		Offer o = OFFERS.remove(p.getUUID());
		if (o != null && now < o.until && p.level().getServer().getPlayerList().getPlayer(o.from) instanceof ServerPlayer q && q.level() == p.level() && q.distanceTo(p) < 6 && ready(q, o.potara, true)) { if (ready(p, o.potara, true)) start(q, p, null, o.potara); return; }
		var e = p.level().getEntity(id); if (e == null || e.distanceTo(p) > 6) { say(p, potara ? "dbcport.fuse_nobody_potara" : "dbcport.fuse_nobody"); return; }
		if (e instanceof Fighter f && f.mode() == Fighter.RESIDENT) {
			if (d.race == 3 && (f.kind().equals("kami") || f.kind().startsWith("Namekian"))) { takeIn(p, f); return; }
			if (!PARTNERS.contains(f.kind())) { say(p, "dbcport.fuse_cannot", f.getDisplayName()); return; }
			if (ready(p, potara, false)) start(p, null, f, potara); return;
		}
		if (e instanceof ServerPlayer q) {
			if (!ready(p, potara, false)) return; if (!ready(q, potara, false)) { say(p, "dbcport.fuse_cannot", q.getDisplayName()); return; }
			OFFERS.put(q.getUUID(), new Offer(p.getUUID(), potara, now + 200)); say(p, "dbcport.fuse_asked", q.getDisplayName()); q.sendSystemMessage(Component.translatable(potara ? "dbcport.fuse_offer_potara" : "dbcport.fuse_offer", p.getDisplayName(), Component.keybind("key.dbcport.fuse"))); return;
		}
		say(p, "dbcport.fuse_cannot", e.getDisplayName());
	}
	private static boolean ready(ServerPlayer p, boolean potara, boolean again) {
		PlayerData d = DbcPort.get(p); if (!d.created() || d.fuse > 0 || !p.isAlive() || p.isSpectator() || inside(p)) return false;
		if (d.fuseRest > 0) { say(p, "dbcport.fuse_rest", (d.fuseRest + MINUTE - 1) / MINUTE); return false; }
		if (!potara && d.skill(Skills.FUSION) < 1) { say(p, "dbcport.fuse_unknown"); return false; }
		return true;
	}

	private static void start(ServerPlayer host, ServerPlayer guest, Fighter master, boolean potara) {
		if (potara) { fuse(host, guest, master, POTARA); return; }
		Dance n = new Dance(); n.host = host; n.guest = guest; n.master = master; n.from = host.position(); DANCES.put(host.getUUID(), n);
		// Side by side, two steps apart, both looking the same way
		Vec3 right = Vec3.directionFromRotation(0, host.getYRot() + 90), at = host.position().add(right.scale(2.6));
		if (host.level().noCollision(guest == null ? master : guest, (guest == null ? master : guest).getBoundingBox().move(at.subtract((guest == null ? master : guest).position())))) { if (guest != null) guest.teleportTo(host.level(), at.x, at.y, at.z, Set.of(), host.getYRot(), 0F, true); else master.teleportTo(at.x, at.y, at.z); }
		DbcPort.sound(host, "fuse_start", 1F); say(host, "dbcport.fuse_dance"); if (guest != null) say(guest, "dbcport.fuse_dance");
	}
	/** How strong a fighter stands there right now: the dance needs both to be equal. */
	static double strength(PlayerData d) { return (d.formAttr(Formulas.STR) + d.formAttr(Formulas.DEX) + d.formAttr(Formulas.WIL)) * (double) Math.max(1, d.release); }
	/** 40% for someone who has just learned it, certain at level 10; two players who differ in power fail far more often. A master lowers his strength to yours, as Trunks did for Goten. */
	static double chance(PlayerData a, PlayerData b) { double level = b == null ? a.skill(Skills.FUSION) : (a.skill(Skills.FUSION) + b.skill(Skills.FUSION)) / 2.0, same = b == null ? 1 : Math.min(strength(a), strength(b)) / Math.max(strength(a), strength(b)); return Math.min(1, 0.34 + 0.066 * level) * same * same; }

	private static void dance(Dance n) {
		ServerPlayer h = n.host; boolean gone = h.isRemoved() || !h.isAlive() || DbcPort.get(h).fuse > 0 || n.guest != null && (n.guest.isRemoved() || !n.guest.isAlive() || n.guest.level() != h.level() || n.guest.distanceTo(h) > 6) || n.master != null && (n.master.isRemoved() || n.master.distanceTo(h) > 6) || h.position().distanceToSqr(n.from) > 2.25;
		if (gone) { DANCES.remove(h.getUUID()); DbcPort.setPose(h, DbcPort.POSE_NONE); if (n.guest != null) DbcPort.setPose(n.guest, DbcPort.POSE_NONE); say(h, "dbcport.fuse_broken"); return; }
		int step = 2 - Math.max(0, n.left - 1) / (DANCE_TICKS / 3); DbcPort.setPose(h, DbcPort.POSE_DANCE + step); if (n.guest != null) DbcPort.setPose(n.guest, DbcPort.POSE_DANCE + 3 + step); else n.master.dance(h, step);
		if (--n.left > 0) return;
		DANCES.remove(h.getUUID()); DbcPort.setPose(h, DbcPort.POSE_NONE); if (n.guest != null) DbcPort.setPose(n.guest, DbcPort.POSE_NONE);
		boolean ok = luck >= 0 ? luck == 1 : h.getRandom().nextDouble() < chance(DbcPort.get(h), n.guest == null ? null : DbcPort.get(n.guest));
		fuse(h, n.guest, n.master, ok ? DANCE : h.getRandom().nextBoolean() ? FAT : SKINNY);
	}

	/** "Goten" and "Trunks" make "Gonks" (JRMCoreH: the first half of one name, the second half of the other). */
	public static String blend(String a, String b) { return a.substring(0, (a.length() + 1) / 2) + b.substring(b.length() / 2).toLowerCase(java.util.Locale.ROOT); }

	static void fuse(ServerPlayer h, ServerPlayer q, Fighter f, int type) {
		PlayerData d = DbcPort.get(h).copy(), e = q == null ? null : DbcPort.get(q); boolean bad = type == FAT || type == SKINNY; double part = d.body / (double) d.maxBody(), ki = d.ki / (double) d.maxKi();
		if (e != null) { part = (part + e.body / (double) e.maxBody()) / 2; ki = (ki + e.ki / (double) e.maxKi()) / 2; }
		for (int i = 0; i < 6; i++) {
			// A master meets the dancer's own strength; with the earrings he need not hold back
			double other = e != null ? e.attrs[i] : d.attrs[i] * (type == POTARA ? 1.25 : 1); d.fuseAttrs[i] = (int) Math.max(1, bad ? (d.attrs[i] + other) / 2 * FAILED : (d.attrs[i] + other) * (i == Formulas.MND ? 1 : POWER));
		}
		if (type != POTARA) Forms.drop(d); d.fuse = type; d.fuseTime = (int) (MINUTE * (type == POTARA ? Config.get().potaraMinutes : Config.get().fusionMinutes)); d.fuseWith = q == null ? f.kind() : q.getUUID().toString();
		String name = blend(h.getScoreboardName(), q == null ? SHORT.get(f.kind()) : q.getScoreboardName()); d.fuseName = type == FAT ? "Fat " + name : type == SKINNY ? "Skinny " + name : name;
		d.body = (int) Math.max(1, d.maxBody() * part); d.ki = (int) (d.maxKi() * ki); d.stamina = d.maxStamina(); DbcPort.set(h, d);
		if (f != null) f.vanish(); if (q != null) { q.setAttached(INSIDE, new Inside(h.getUUID().toString(), q.gameMode().getId())); q.setGameMode(GameType.SPECTATOR); q.setCamera(h); }
		ServerLevel l = h.level(); l.sendParticles(ParticleTypes.END_ROD, h.getX(), h.getY() + 1, h.getZ(), 90, 0.3, 0.8, 0.3, 0.25); l.sendParticles(ParticleTypes.EXPLOSION, h.getX(), h.getY() + 1, h.getZ(), 1, 0, 0, 0, 0);
		DbcPort.sound(h, "fuse_done", 1F); Component c = Component.translatable(bad ? "dbcport.fuse_failed" : "dbcport.fused", d.fuseName); h.sendSystemMessage(c); if (q != null) { q.sendSystemMessage(c); q.sendSystemMessage(Component.translatable("dbcport.fuse_watch", h.getName())); }
	}

	/** Two bodies again: each keeps the share of health that was left, and half the Ki is gone. */
	static void end(ServerPlayer h, String why) {
		PlayerData d = DbcPort.get(h).copy(); if (d.fuse == 0) return; double part = Math.max(0.1, d.body / (double) d.maxBody()), ki = d.ki / (double) d.maxKi() / 2; String with = d.fuseWith; boolean bad = failed(d);
		clear(d); if (!bad) d.fuseRest = (int) (MINUTE * Config.get().fusionRestMinutes); d.body = (int) Math.max(1, d.maxBody() * part); d.ki = (int) (d.maxKi() * ki); d.stamina = Math.min(d.stamina, d.maxStamina()); d.release = Math.min(d.release, d.maxRelease()); DbcPort.set(h, d);
		h.setHealth(DbcPort.mirrorHealth(h, d)); if (h.level() instanceof ServerLevel l) l.sendParticles(ParticleTypes.POOF, h.getX(), h.getY() + 1, h.getZ(), 30, 0.4, 0.8, 0.4, 0.05); DbcPort.sound(h, "descend", 1F); h.sendSystemMessage(Component.translatable(why));
		ServerPlayer q = partner(h, with); if (q != null) { release(q, h, part, ki, d.fuseRest); q.sendSystemMessage(Component.translatable(why)); }
	}
	/** Forgets the fusion without giving anything back. */
	static void clear(PlayerData d) { Forms.drop(d); d.fuse = NONE; d.fuseTime = 0; d.fuseName = d.fuseWith = ""; java.util.Arrays.fill(d.fuseAttrs, 0); }
	private static ServerPlayer partner(ServerPlayer h, String with) { try { return with.length() == 36 ? h.level().getServer().getPlayerList().getPlayer(UUID.fromString(with)) : null; } catch (IllegalArgumentException e) { return null; } }
	private static void release(ServerPlayer q, ServerPlayer h, double part, double ki, int rest) {
		Inside in = q.getAttached(INSIDE); if (in == null) return; q.removeAttached(INSIDE); q.setCamera(q); if (h != null) q.teleportTo(h.level(), h.getX(), h.getY(), h.getZ(), Set.of(), h.getYRot(), 0F, true); q.setGameMode(GameType.byId(in.mode));
		PlayerData e = DbcPort.get(q).copy(); if (!e.created()) return; e.body = (int) Math.max(1, e.maxBody() * part); e.ki = (int) (e.maxKi() * ki); e.fuseRest = Math.max(e.fuseRest, rest); DbcPort.set(q, e); q.setHealth(DbcPort.mirrorHealth(q, e));
	}
	/** Both learn from what the fused fighter goes through. */
	static void share(ServerPlayer h, PlayerData d, long tp) { ServerPlayer q = d.fuse > 0 && tp > 0 ? partner(h, d.fuseWith) : null; if (q == null) return; PlayerData e = DbcPort.get(q).copy(); e.tp = (int) Math.min(Formulas.MAX_TP, e.tp + tp); DbcPort.set(q, e); }

	/** Gotenks ran out early as a Super Saiyan 3, Super Saiyan 4 Gogeta after ten minutes instead of thirty, and Vegito Blue before forty of his sixty were over. */
	static double haste(PlayerData d) {
		if (failed(d)) return 1; double v = d.mode > 0 ? 2 : !Formulas.saiyan(d.race) ? d.state > Forms.base(d.race) ? 1.5 : 1 : d.state == 6 || d.state == Formulas.SS4 ? 3 : Forms.god(d.race, d.state) ? 1.6 : d.state == 5 ? 1.5 : 1;
		return d.kaio > 0 ? v * 1.5 : v;
	}
	/** Spending the whole Ki pool costs five minutes. */
	static void spent(PlayerData d, int cost) { if (d.fuse > 0 && !failed(d)) d.fuseTime = Math.max(1, d.fuseTime - (int) (5.0 * MINUTE * cost / Math.max(1, d.maxKi()))); }

	/** Once every 101 ticks, on the copy that is about to be stored. */
	static void clock(PlayerData d) { if (d.fuse > 0) d.fuseTime -= (int) (101 * haste(d)); else if (d.fuseRest > 0) d.fuseRest = Math.max(0, d.fuseRest - 101); }
	static void tick(ServerPlayer p) {
		Dance n = DANCES.get(p.getUUID()); if (n != null) dance(n); PlayerData d = DbcPort.get(p);
		if (d.fuse > 0) {
			if (d.fuseTime <= 0) end(p, failed(d) ? "dbcport.fuse_over_bad" : "dbcport.fuse_over");
			else if (d.fuseWith.length() == 36 && p.tickCount % 20 == 0) { ServerPlayer q = partner(p, d.fuseWith); if (q == null || !inside(q)) end(p, "dbcport.fuse_lost"); }
		}
		Inside in = p.getAttached(INSIDE); if (in == null) return; ServerPlayer h = p.level().getServer().getPlayerList().getPlayer(UUID.fromString(in.host));
		if (h == null || !DbcPort.get(h).fuseWith.equals(p.getUUID().toString())) { release(p, h, 0.5, 0.5, 0); return; }
		if (h.level() != p.level()) p.teleportTo(h.level(), h.getX(), h.getY(), h.getZ(), Set.of(), h.getYRot(), 0F, true); if (p.gameMode() != GameType.SPECTATOR) p.setGameMode(GameType.SPECTATOR); if (p.getCamera() != h) p.setCamera(h);
	}
	static void left(ServerPlayer p) { DANCES.remove(p.getUUID()); OFFERS.remove(p.getUUID()); SURE.remove(p.getUUID()); PlayerData d = DbcPort.get(p); if (d.fuse > 0 && d.fuseWith.length() == 36) end(p, "dbcport.fuse_lost"); }

	/** Piccolo took in Nail, then Kami. The other one's strength stays for good; Kami's body keeps teaching here, or his lessons would be lost. */
	private static void takeIn(ServerPlayer p, Fighter f) {
		PlayerData d = DbcPort.get(p).copy(); boolean kami = f.kind().equals("kami"); int flag = kami ? Forms.KAMI : Forms.NAIL; if ((d.flags & flag) != 0) { say(p, kami ? "dbcport.taken_kami" : "dbcport.taken_nail"); return; }
		long now = p.level().getServer().getTickCount(); Long t = SURE.remove(p.getUUID()); if (t == null || now - t > 100) { SURE.put(p.getUUID(), now); say(p, "dbcport.take_in_sure", f.getDisplayName()); return; }
		d.flags |= flag; DbcPort.set(p, d); p.level().sendParticles(ParticleTypes.END_ROD, p.getX(), p.getY() + 1, p.getZ(), 60, 0.4, 0.8, 0.4, 0.15); DbcPort.sound(p, "fuse_done", 1F); p.sendSystemMessage(Component.translatable("dbcport.took_in", f.getDisplayName(), (int) (TAKEN_IN * 100))); if (!kami) f.vanish();
	}
	/** The master is part of the player now, so his place stays empty. */
	static boolean away(ServerPlayer p, String kind) { return DbcPort.get(p).fuseWith.equals(kind); }
	public static List<String> partners() { return List.copyOf(PARTNERS); }
}
