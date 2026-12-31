package dbcport;

import com.google.gson.JsonObject;
import com.mojang.serialization.Codec;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentSyncPredicate;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

/** Not in the original: people who walk the pavements of West City, and those at home in Capsule Corp and Goku's house, who have a small job for you every day. All data is in town.json (tools/make_town.py). */
public final class Town {
	private Town() {}
	public record Job(List<String> bring, int n, float share, String give, int much, boolean once) {
		/** Without anything to bring it is a round in the gravity room. */
		public boolean round() { return bring.isEmpty(); }
	}
	public record Home(String building, int x, int y, int z, List<Job> jobs) {}
	/** Everybody who walks here, and under which name their lines are found. */
	public static final Map<String, String> WALKERS = new LinkedHashMap<>(); private static final List<String> KINDS; public static final Map<String, Home> HOMES = new LinkedHashMap<>();
	static {
		JsonObject o = Story.json("town.json").getAsJsonObject(); o.getAsJsonObject("walkers").entrySet().forEach(w -> WALKERS.put(w.getKey(), w.getValue().getAsString())); KINDS = List.copyOf(WALKERS.keySet());
		for (var e : o.getAsJsonObject("homes").entrySet()) {
			JsonObject h = e.getValue().getAsJsonObject(); var at = h.getAsJsonArray("at"); List<Job> jobs = new ArrayList<>();
			for (var q : h.getAsJsonArray("jobs")) { JsonObject j = q.getAsJsonObject(); List<String> l = new ArrayList<>(); j.getAsJsonArray("bring").forEach(b -> l.add(b.getAsString())); jobs.add(new Job(l, j.get("n").getAsInt(), j.get("share").getAsFloat(), j.get("give").getAsString(), j.get("much").getAsInt(), j.get("once").getAsBoolean())); }
			HOMES.put(e.getKey(), new Home(at.get(0).getAsString(), at.get(1).getAsInt(), at.get(2).getAsInt(), at.get(3).getAsInt(), jobs));
		}
	}

	// ---- Jobs ----
	/** How many jobs were done for each, under "Name!" the day after the last one, and under "round" 1 once a round in the gravity room is finished. */
	private static final AttachmentType<Map<String, Integer>> DONE = AttachmentRegistry.create(DbcPort.id("town_jobs"), b -> b.persistent(Codec.unboundedMap(Codec.STRING, Codec.INT)).copyOnDeath().syncWith(ByteBufCodecs.<io.netty.buffer.ByteBuf, String, Integer, Map<String, Integer>>map(HashMap::new, ByteBufCodecs.STRING_UTF8, ByteBufCodecs.VAR_INT).cast(), AttachmentSyncPredicate.targetOnly()));
	static void init() {}
	private static int get(Player p, String k) { return p.getAttachedOrElse(DONE, Map.of()).getOrDefault(k, 0); }
	private static int day(Player p) { return (int) (p.level().getGameTime() / 24000) + 1; }
	/** Which job it is now; they take turns, one a day. */
	public static int job(Player p, String who) { return get(p, who) % HOMES.get(who).jobs.size(); }
	public static boolean rested(Player p, String who) { return get(p, who + "!") != day(p); }
	public static int pay(PlayerData d, Job j) { return (int) ((300 + 15.0 * Forms.level(d.attrs)) * j.share); }
	private static boolean fits(Job j, ItemStack s) { return !s.isEmpty() && j.bring.contains(BuiltInRegistries.ITEM.getKey(s.getItem()).toString()); }
	public static int has(Player p, Job j) { if (j.round()) return Math.min(1, get(p, "round")); int n = 0; var v = p.getInventory(); for (int i = 0; i < v.getContainerSize(); i++) if (fits(j, v.getItem(i))) n += v.getItem(i).getCount(); return n; }
	static void round(ServerPlayer p) { set(p, "round", 1); }
	private static void set(ServerPlayer p, String k, int n) { Map<String, Integer> m = new HashMap<>(p.getAttachedOrElse(DONE, Map.of())); m.put(k, n); p.setAttached(DONE, m); }
	static void hand(ServerPlayer p, int who) {
		List<String> all = List.copyOf(HOMES.keySet()); if (who < 0 || who >= all.size()) return; String k = all.get(who); PlayerData d = DbcPort.get(p).copy(); if (!d.created() || !Masters.near(p, k) || !rested(p, k)) return;
		int times = get(p, k); Job j = HOMES.get(k).jobs.get(job(p, k)); if (has(p, j) < j.n) return;
		if (j.round()) set(p, "round", 0); else { int left = j.n; var v = p.getInventory(); for (int i = 0; i < v.getContainerSize() && left > 0; i++) if (fits(j, v.getItem(i))) { int t = Math.min(left, v.getItem(i).getCount()); v.getItem(i).shrink(t); left -= t; } v.setChanged(); }
		set(p, k, times + 1); set(p, k + "!", day(p)); int won = pay(d, j); d.tp = (int) Math.min(Formulas.MAX_TP, (long) d.tp + won); DbcPort.set(p, d); DbcPort.sound(p, "powerup", 0.6F);
		if (!j.give.isEmpty() && (!j.once || times < HOMES.get(k).jobs.size())) Gear.give(p, new ItemStack(BuiltInRegistries.ITEM.getValue(Identifier.parse(j.give)), j.much));
		p.sendOverlayMessage(Component.translatable("dbcport.home.paid", won));
	}

	// ---- Walkers ----
	/** The streets of tools/make_west_city.py: ten each way, 50 blocks apart, a pavement on both sides of each. Capsule Corp's plot takes the middle. */
	private static final int STREETS = 10, APART = 50, SIZE = 9 * APART + 12, PLOT0 = 165, PLOT1 = 297, MANY = 14, NIGHT = 5; private static final double SEEN = 72;
	/** A corner is a number from 0 to 19 each way: the street, and which of its two pavements. */
	private static int line(int corner, int lane) { return 6 + APART * (corner / 2) + (corner % 2 == 0 ? -lane : lane); }
	public static boolean corner(int i, int j) { if (i < 0 || j < 0 || i >= STREETS * 2 || j >= STREETS * 2) return false; int x = line(i, 8), z = line(j, 8); return x >= 0 && z >= 0 && x <= SIZE && z <= SIZE && !(x >= PLOT0 && x <= PLOT1 && z >= PLOT0 && z <= PLOT1); }
	/** On the way to the corner i, j from the direction dx, dz, on the inner or the outer edge of the pavement. */
	static final class Walk { int i, j, dx, dz, lane, pause, stuck; double speed, last; }
	static List<Fighter> walkers(ServerLevel l, ServerPlayer p, double r) { return l.getEntitiesOfClass(Fighter.class, new AABB(p.blockPosition()).inflate(r), f -> f.mode() == Fighter.CITIZEN); }
	static void tick(ServerPlayer p) {
		if (p.tickCount % 20 != 3 || p.level().dimension() != Level.OVERWORLD) return; ServerLevel l = p.level(); BlockPos c = Places.of(l.getServer()).get(Places.CITY); if (c == null) return;
		if (p.getX() < c.getX() - 40 || p.getZ() < c.getZ() - 40 || p.getX() > c.getX() + SIZE + 40 || p.getZ() > c.getZ() + SIZE + 40 || Math.abs(p.getY() - c.getY()) > 60) return;
		boolean night = l.getOverworldClockTime() % 24000L > 13000L; int there = walkers(l, p, 64).size(); if (there >= (night ? NIGHT : MANY)) return; RandomSource r = l.getRandom();
		for (int n = 0, made = 0; n < 60 && made < 3; n++) {
			int i = (int) Math.floorDiv((long) (p.getX() - c.getX() - 6 + 25), APART) * 2 + r.nextInt(4) - 1, j = (int) Math.floorDiv((long) (p.getZ() - c.getZ() - 6 + 25), APART) * 2 + r.nextInt(4) - 1; boolean x = r.nextBoolean(); int s = r.nextBoolean() ? 1 : -1, a = i - (x ? s : 0), b = j - (x ? 0 : s);
			if (!corner(i, j) || !corner(a, b)) continue; Walk w = new Walk(); w.i = i; w.j = j; w.dx = x ? s : 0; w.dz = x ? 0 : s; w.lane = r.nextBoolean() ? 6 : 8;
			double k = r.nextDouble(), px = c.getX() + 0.5 + line(a, w.lane) + (line(i, w.lane) - line(a, w.lane)) * k, pz = c.getZ() + 0.5 + line(b, w.lane) + (line(j, w.lane) - line(b, w.lane)) * k, far = Math.hypot(px - p.getX(), pz - p.getZ());
			BlockPos at = BlockPos.containing(px, c.getY(), pz); if (far < (there == 0 ? 10 : 20) || far > 46 || !l.isLoaded(at) || !free(l, at)) continue;
			// Never two of a kind at the same time
			String kind = KINDS.get(r.nextInt(KINDS.size())); if (walkers(l, p, 64).stream().anyMatch(f -> WALKERS.get(f.kind()).equals(WALKERS.get(kind)))) continue;
			w.speed = 0.45 + r.nextDouble() * 0.11; Fighter.citizen(l, kind, px, at.getY(), pz, w); made++; there++; if (there >= (night ? NIGHT : MANY)) return;
		}
	}
	private static boolean free(ServerLevel l, BlockPos at) { return l.getBlockState(at).getCollisionShape(l, at).isEmpty() && l.getBlockState(at.above()).getCollisionShape(l, at.above()).isEmpty() && !l.getBlockState(at.below()).getCollisionShape(l, at.below()).isEmpty(); }
	/** One tick of a stroll. */
	static void walk(Fighter f, Walk w) {
		ServerLevel l = (ServerLevel) f.level(); BlockPos c = Places.of(l.getServer()).get(Places.CITY);
		if (f.tickCount % 20 == 0 && (c == null || !l.hasNearbyAlivePlayer(f.getX(), f.getY(), f.getZ(), SEEN) || Math.abs(f.getY() - c.getY()) > 8)) { f.discard(); return; } if (c == null) return;
		if (w.pause > 0) { w.pause--; Player p = l.getNearestPlayer(f, 8); if (p != null) { f.getLookControl().setLookAt(p, 30F, 30F); if (w.pause % 5 == 0) f.turnTo(p); } return; }
		double x = c.getX() + 0.5 + line(w.i, w.lane), z = c.getZ() + 0.5 + line(w.j, w.lane), gap = Math.hypot(x - f.getX(), z - f.getZ());
		if (gap < 0.7) { next(f.getRandom(), w); w.stuck = 0; return; }
		if (f.tickCount % 20 == 0) { double s = f.getX() + f.getZ(); w.stuck = Math.abs(s - w.last) < 0.3 ? w.stuck + 1 : 0; w.last = s; if (w.stuck == 3) { w.i -= w.dx; w.j -= w.dz; w.dx = -w.dx; w.dz = -w.dz; } if (w.stuck > 6) { f.discard(); return; } }
		f.getMoveControl().setWantedPosition(x, f.getY(), z, w.speed);
	}
	/** At a corner: mostly straight on, sometimes round it, back only where nothing else is left. */
	static void next(RandomSource r, Walk w) {
		int[][] ways = r.nextInt(3) > 0 ? new int[][] {{w.dx, w.dz}, {w.dz, w.dx}, {-w.dz, -w.dx}, {-w.dx, -w.dz}} : r.nextBoolean() ? new int[][] {{w.dz, w.dx}, {-w.dz, -w.dx}, {w.dx, w.dz}, {-w.dx, -w.dz}} : new int[][] {{-w.dz, -w.dx}, {w.dz, w.dx}, {w.dx, w.dz}, {-w.dx, -w.dz}};
		for (int[] d : ways) if (corner(w.i + d[0], w.j + d[1])) { w.dx = d[0]; w.dz = d[1]; w.i += w.dx; w.j += w.dz; return; }
	}
	static void talk(ServerPlayer p, Fighter f, Walk w) { w.pause = 80; f.turnTo(p); p.sendSystemMessage(Component.empty().append(f.getTypeName()).append(": ").append(Component.translatable("dbcport.town." + WALKERS.get(f.kind()) + f.getRandom().nextInt(3)))); }
}
