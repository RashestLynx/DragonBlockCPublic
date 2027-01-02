package dbcport;

import java.util.List;
import net.minecraft.server.level.ServerPlayer;

/** Test-only door to package-private code. */
public final class StoryAccess {
	/** No super attacks for now: a test of the fists needs quiet. */
	public static void calm(Fighter f) { f.superClock = 0; }
	/** Chases at once. @return the Stamina it took, before any of it can come back */
	public static int chase(net.minecraft.server.level.ServerPlayer p) { int was = DbcPort.get(p).stamina; Melee.chase(p); return was - DbcPort.get(p).stamina; }
	public static boolean busy(Fighter f) { return f.charging(); }
	public static void count(ServerPlayer p, int n) { Story.count(p, 0, n); }
	/** One due moment of the wild spawner. */
	public static void wild(ServerPlayer p, int every) { p.tickCount += every - Math.floorMod(p.tickCount + p.getId(), every); Wild.around(p); }
	/** The story as if all but the last mission, or all of it, were done. */
	public static void story(ServerPlayer p, boolean all) { StoryData d = new StoryData().copy(); for (var a : Story.SAGAS) d.progress.add(a.missions().size()); if (!all) d.progress.set(d.progress.size() - 1, d.progress.getLast() - 1); Story.set(p, d); if (d.finished() != all) throw new AssertionError("finished"); }
	/** Due moments of the spawner for bands, without the rest between two of them. @return the size of the first band that came, 0 for none */
	public static int raids(ServerPlayer p, int tries) { for (int i = 0; i < tries; i++) { Wild.NEXT.remove(p.getUUID()); wild(p, 600); int n = bands(p).size(); if (n > 0) return n; } return 0; }
	public static List<Wild> bands(ServerPlayer p) { return p.level().getEntitiesOfClass(Wild.class, p.getBoundingBox().inflate(128), w -> w.band() != null && w.isAlive()); }
	public static void ready(net.minecraft.world.entity.LivingEntity e) { try { for (Class<?> k = e.getClass(); k != null; k = k.getSuperclass()) for (var f : k.getDeclaredFields()) if (f.getName().equals("invulnerableTime")) { f.setAccessible(true); f.setInt(e, 0); } } catch (ReflectiveOperationException x) { throw new AssertionError(x); } }
	public static boolean angry(Wild w) { return w.mood() > 0; }
	public static String mood(Wild w) { return "angry " + w.mood() + " path " + !w.getNavigation().isDone(); }
	/** Old saved progress, read as the game reads it. */
	public static StoryData old(int saga, List<Integer> progress) { var o = new com.google.gson.JsonObject(); o.addProperty("saga", saga); o.addProperty("alignment", 100); o.addProperty("active", true); o.addProperty("original_strength", false); var a = new com.google.gson.JsonArray(); progress.forEach(a::add); o.add("progress", a); o.add("counts", new com.google.gson.JsonArray()); return StoryData.CODEC.parse(com.mojang.serialization.JsonOps.INSTANCE, o).getOrThrow(); }
	public static StoryData again(StoryData d) { return StoryData.CODEC.parse(com.mojang.serialization.JsonOps.INSTANCE, StoryData.CODEC.encodeStart(com.mojang.serialization.JsonOps.INSTANCE, d).getOrThrow()).getOrThrow(); }
	/** Why the spawner refuses: how often each condition fails in 300 tries. */
	public static String why(ServerPlayer p) {
		var l = p.level(); var r = p.getRandom(); int chunk = 0, low = 0, wet = 0, list = 0, tight = 0, fine = 0; String at = "";
		for (int i = 0; i < 300; i++) {
			double a = r.nextDouble() * Math.PI * 2, far = 28 + r.nextInt(28); int x = (int) (p.getX() + Math.cos(a) * far), z = (int) (p.getZ() + Math.sin(a) * far); if (!l.hasChunk(x >> 4, z >> 4)) { chunk++; continue; }
			var b = l.getHeightmapPos(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, new net.minecraft.core.BlockPos(x, 0, z)); at = b + " " + l.getBlockState(b.below());
			if (b.getY() <= l.getMinY() + 1) { low++; continue; } if (!l.getFluidState(b.below()).isEmpty()) { wet++; continue; } var v = net.minecraft.world.phys.Vec3.atBottomCenterOf(b); if (!l.noCollision(new net.minecraft.world.phys.AABB(v, v).inflate(0.3, 0, 0.3).expandTowards(0, 2, 0))) { tight++; continue; } fine++;
		}
		return l.dimension() + " player " + p.position() + " " + l.getDifficulty() + " mobs " + l.getGameRules().get(net.minecraft.world.level.gamerules.GameRules.SPAWN_MOBS) + " rate " + Config.get().wildCreatures + Config.get().wildCreatureRate + " | no chunk " + chunk + " low " + low + " wet " + wet + " tight " + tight + " fine " + fine + " | last " + at;
	}
	public static void start(ServerPlayer p) { Story.handle(p, Story.START, 0); }
	public static net.minecraft.world.entity.Entity owner(Fighter f) { return f.getOwner(); }
	public static void clear(ServerPlayer p) { Fighter.dismiss(p, true); }
	public static void trio(ServerPlayer p, String... k) { for (int i = 0; i < k.length; i++) { Fighter f = Fighter.spawn(p, k[i], new net.minecraft.world.phys.Vec3(p.getX() + (i - 1) * 1.6, p.getY(), p.getZ() + 3.4)); f.setup(Fighter.FRIEND, -1, 1, 0, null); f.setNoAi(true); } }
	/** Two rows of characters facing south to north, toward the player. */
	public static void line(ServerPlayer p, List<String> kinds) {
		clear(p);
		for (int i = 0; i < kinds.size(); i++) { Fighter f = Fighter.spawn(p, kinds.get(i), new net.minecraft.world.phys.Vec3(p.getX() + (i % 7 - 3) * 1.7, p.getY() + (i / 7) * 0, p.getZ() + 6 + i / 7 * 4)); f.setup(Fighter.FRIEND, -1, 1, 0, null); f.setNoAi(true); }
	}
	/** How many of a building's blocks are in the world, and how many it has. */
	public static int[] standing(net.minecraft.server.MinecraftServer m, String world, String name, net.minecraft.core.BlockPos at) {
		net.minecraft.server.level.ServerLevel l = null; for (net.minecraft.server.level.ServerLevel q : m.getAllLevels()) if (q.dimension().identifier().toString().equals(world)) l = q;
		int ok = 0, all = 0; java.util.Map<String, Integer> miss = new java.util.HashMap<>(); for (Buildings.Part p : Buildings.MOVABLE.get(name)) { all++; if (l.getBlockState(p.pos().offset(at)).is(p.state().getBlock()) || p.state().is(net.minecraft.world.level.block.Blocks.GRASS_BLOCK) && l.getBlockState(p.pos().offset(at)).is(net.minecraft.world.level.block.Blocks.DIRT)) ok++; else miss.merge(p.state().getBlock() + "->" + l.getBlockState(p.pos().offset(at)).getBlock(), 1, Integer::sum); }
		if (!miss.isEmpty()) System.out.println("[DBC-TEST] " + name + " differs " + miss); return new int[] {ok, all};
	}
	/** As if the player had been in the Time Chamber for almost the whole day it allows. */
	public static void almostOut(net.minecraft.server.level.ServerPlayer p) { p.setAttached(Worlds.INSIDE, 23990); }
	public static void hold(net.minecraft.world.entity.Entity e, int ticks) { Fighter.hold(e, ticks, true); }
}
