package dbcport.test;

import static dbcport.test.PlaythroughTest.*;

import dbcport.DbcPort;
import dbcport.Fighter;
import dbcport.Formulas;
import dbcport.PlayerData;
import dbcport.StoryAccess;
import dbcport.client.DbcPortClient;
import dbcport.client.StoryScreen;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.function.DoubleFunction;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.fabricmc.fabric.api.client.gametest.v1.screenshot.TestScreenshotOptions;
import net.minecraft.client.CameraType;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/** The showcase: scenes with a moving camera, 30 pictures for every 20 ticks, and a list of the sounds that belong to them. DBC_PART film1 or film2; FILM names the scenes to shoot (all if empty). */
final class Film {
	private static final boolean TALL = "1".equals(System.getenv("TALL"));
	private static int W = TALL ? 1080 : 1920, H = TALL ? 1920 : 1080;
	/** Tall films (phone format) have longer takes from further back. */
	private static int len(int wide, int tall) { return TALL ? tall : wide; }
	private static double far(double wide, double tall) { return TALL ? tall : wide; }
	private static final Path OUT = Path.of("film").toAbsolutePath();
	private static final StringBuilder SOUNDS = new StringBuilder();
	private static String scene; private static int tick; private static java.util.function.IntConsumer each;

	private static boolean want(String n) { String f = System.getenv("FILM"); return f == null || f.isBlank() || List.of(f.split(",")).contains(n); }

	/** pos and at give the camera's place and what it looks at, by tick; both null keeps the player's own view. */
	private static void shoot(ClientGameTestContext c, String name, int from, int ticks, DoubleFunction<Vec3> pos, DoubleFunction<Vec3> at) {
		scene = name;
		for (int i = from; i < from + ticks; i++) {
			int k = i; tick = i;
			if (pos != null) c.runOnClient(m -> { FilmCamera.to = pos.apply(k + 1); FilmCamera.fromAt = at.apply(k); FilmCamera.toAt = at.apply(k + 1); m.options.setCameraType(CameraType.THIRD_PERSON_BACK); FilmCamera.from = pos.apply(k); });
			for (float d : i % 2 == 0 ? new float[] {0F, 2 / 3F} : new float[] {1 / 3F}) { if (FilmCamera.clock != 0) FilmCamera.clock += 33; c.takeScreenshot(TestScreenshotOptions.of(String.format("%05d", (int) Math.round((i + d) * 1.5))).disableCounterPrefix().withDeltaTicks(d).withSize(W, H).withDestinationDir(OUT.resolve(name))); }
			if (each != null) each.accept(i); c.waitTick();
		}
		scene = null;
	}
	/** A camera on a circle: angles in degrees, 0 is south of the subject. */
	private static DoubleFunction<Vec3> orbit(Vec3 mid, double r, double up, double from, double perTick) { return t -> { double a = Math.toRadians(from + perTick * t); return mid.add(Math.sin(a) * r, up, Math.cos(a) * r); }; }
	private static DoubleFunction<Vec3> still(Vec3 v) { return t -> v; }
	private static DoubleFunction<Vec3> glide(Vec3 a, Vec3 b, int ticks) { return t -> { double f = Math.min(1, Math.max(0, t / ticks)); f = f * f * (3 - 2 * f); return a.lerp(b, f); }; }
	private static void view(ClientGameTestContext c, CameraType t) { c.runOnClient(m -> { FilmCamera.from = null; m.options.setCameraType(t); }); }
	private static void hud(ClientGameTestContext c, boolean on) { c.runOnClient(m -> { m.gui.hud.getChat().clearMessages(true); if (m.gui.hud.isHidden() == on) m.gui.hud.toggle(); }); }
	/** Lets the camera's picture settle and the land around it load. */
	private static void settle(ClientGameTestContext c, DoubleFunction<Vec3> pos, DoubleFunction<Vec3> at, int ticks) { c.runOnClient(m -> { FilmCamera.to = pos.apply(0); FilmCamera.fromAt = FilmCamera.toAt = at.apply(0); m.options.setCameraType(CameraType.THIRD_PERSON_BACK); FilmCamera.from = pos.apply(0); }); c.waitTicks(ticks); }

	static void run(ClientGameTestContext c, String part) {
		c.runOnClient(m -> { m.options.renderDistance().set(14); m.options.fov().set(60); m.options.bobView().set(false);
			m.getSoundManager().addListener((s, e, range, open) -> { if (scene == null) return; double d = s.isRelative() || m.player == null ? 0 : m.player.position().distanceTo(new Vec3(s.getX(), s.getY(), s.getZ())); SOUNDS.append(scene).append('\t').append(tick).append('\t').append(s.getSound().getLocation()).append('\t').append(s.getVolume() * Math.max(0, 1 - d / 32)).append('\t').append(s.getPitch()).append('\n'); }); });
		try (TestSingleplayerContext w = c.worldBuilder().setUseConsistentSettings(false).adjustSettings(o -> { o.setSeed("kakarot"); if (part.equals("film12") || part.equals("film13") || part.equals("film14") || part.equals("film15") || part.equals("film16") || part.equals("film17") || part.equals("film18")) o.setWorldType(java.util.stream.Stream.concat(o.getNormalPresetList().stream(), o.getAltPresetList().stream()).filter(t -> t.preset() != null && t.preset().unwrapKey().orElseThrow().identifier().toString().equals("dbcport:dragon_world")).findFirst().orElseThrow()); }).create()) {
			TestServerContext s = w.getServer(); for (String q : new String[] {"time set 3000", "gamerule minecraft:advance_time false", "gamerule minecraft:advance_weather false", "gamerule minecraft:spawn_mobs false", "gamemode creative @p"}) s.runCommand(q); c.waitTicks(40);
			java.util.Map<String, BlockPos> m = s.computeOnServer(q -> dbcport.Places.of(q));
			if (part.equals("film12")) own(c, s); else if (part.equals("film13")) sights(c, s, m); else if (part.equals("film14")) { to(c, s, "minecraft:overworld", new Vec3(-15831 + 191.5, 68, -4331 + 225.5), 9); PadTest.gym(c, s, new net.minecraft.core.BlockPos(-15831 + 185, 69, -4331 + 225)); } else if (part.equals("film16")) { to(c, s, "minecraft:overworld", new Vec3(-15831 + 191.5, 68, -4331 + 225.5), 9); room(c, s, new BlockPos(-15831 + 185, 69, -4331 + 225)); } else if (part.equals("film17")) PadTest.town(c, s, m); else if (part.equals("film18")) crowd(c, s); else if (part.equals("film15")) { to(c, s, "minecraft:overworld", new Vec3(-15831 + 277.5, 68, -4331 + 225.5), 9); PadTest.tanks(c, s, new net.minecraft.core.BlockPos(-15831 + 185, 69, -4331 + 225)); } else if (part.equals("film1")) stage(c, s, m.get("cell_arena")); else if (part.equals("film2")) places(c, s, m); else if (part.equals("film6")) planet(c, s); else if (part.equals("film10")) lessons(c, s); else { floor(c, s, m.get("cell_arena")); if (part.equals("film20")) windy(c, s); else if (part.equals("film19")) { if (want("kaio20")) kaio20(c, s); if (want("race")) race(c, s); } else if (part.equals("film3")) heroes(c, s); else if (part.equals("film4")) monsters(c, s); else if (part.equals("film5")) supers(c, s); else if (part.equals("film8")) attacks(c, s); else if (part.equals("film9")) howto(c, s); else if (part.equals("film11")) games(c, s); else pad(c, s); }
			Files.createDirectories(OUT); Files.writeString(OUT.resolve("sounds-" + part + ".tsv"), SOUNDS); System.out.println("[DBC-TEST] NEW PART PASSED");
		} catch (java.io.IOException e) { throw new RuntimeException(e); }
	}

	/** The people of West City for a short: all of them in two rows, on their way, a word with one, and the street at night. */
	private static void crowd(ClientGameTestContext c, TestServerContext s) {
		double cx = -15831, cz = -4331; Vec3 mid = new Vec3(cx + 6 + 50 * 7.5, 68, cz + 6 + 50 * 7 + 0.5); hero(s); s.runCommand("gamemode spectator @p"); to(c, s, "minecraft:overworld", mid.add(0, 6, 14), 9); hud(c, false);
		if (want("t1")) {
			s.runOnServer(m -> { var pl = PlaythroughTest.player(m); int i = 0; for (String k : dbcport.Town.WALKERS.keySet()) { var f = dbcport.Fighter.spawn(pl, k, mid.add((i / 2) * 1.5 - 25 + (i % 2) * 0.75, 0, i % 2 * -1.7)); f.setup(dbcport.Fighter.RESIDENT, -1, 1, 0, null); f.setYRot(0); f.setYBodyRot(0); f.setYHeadRot(0); i++; } }); c.waitTicks(50);
			DoubleFunction<Vec3> at = k -> mid.add(-23 + 46 * k / 170, 1.1, -0.8); DoubleFunction<Vec3> pos = k -> at.apply(k).add(1.2, 1.3, 6.2); settle(c, pos, at, 30); shoot(c, "t1", 0, 170, pos, at);
			s.runOnServer(m -> PlaythroughTest.player(m).level().getEntitiesOfClass(dbcport.Fighter.class, PlaythroughTest.player(m).getBoundingBox().inflate(90)).forEach(net.minecraft.world.entity.Entity::discard));
		}
		if (want("say") || want("say6") || want("say8")) {
			String[] who = {"TownReporter", "TownTiger", "TownPunk", "TownGrandma", "TownMouse", "TownMonkey", "TownDoctor", "TownMechanic", "TownSheep"}; int n = 0;
			for (String line : who) { if (!want("say") && !want("say" + n)) { n++; continue; }
				String kind = dbcport.Town.WALKERS.entrySet().stream().filter(q -> q.getValue().equals(line)).findFirst().orElseThrow().getKey(); Vec3 spot = mid.add(n == 0 ? -15 : n == 6 ? -12 : n == 8 ? -6 : -24 + n * 6, 0, 0); float turn = n % 2 == 0 ? 14F : -14F;
				int id = s.computeOnServer(m -> { var pl = PlaythroughTest.player(m); pl.level().getEntitiesOfClass(dbcport.Fighter.class, pl.getBoundingBox().inflate(90)).forEach(net.minecraft.world.entity.Entity::discard); var f = dbcport.Fighter.spawn(pl, kind, spot); f.setup(dbcport.Fighter.RESIDENT, -1, 1, 0, null); f.setNoAi(true); f.setYRot(turn); f.setYBodyRot(turn); f.setYHeadRot(0); return f.getId(); }); c.waitTicks(15);
				double tall = c.computeOnClient(m -> (double) m.level.getEntity(id).getBbHeight()); double side = n % 2 == 0 ? 1 : -1;
				DoubleFunction<Vec3> at = k -> spot.add(0, tall * 0.62, 0), pos = k -> spot.add(side * (0.9 - k * 0.012), tall * 0.8 + 0.1, 0.9 + tall * 1.35 - k * 0.012); settle(c, pos, at, 20);
				each = k -> { float nod = (float) Math.sin(k * 0.55) * (k < 48 ? 7F : 0F), look = (float) (side * 8 + Math.sin(k * 0.17) * 5); s.runOnServer(m -> { var e = PlaythroughTest.player(m).level().getEntity(id); e.setXRot(nod); e.setYHeadRot(-look); PlaythroughTest.player(m).level().getEntitiesOfClass(dbcport.Fighter.class, e.getBoundingBox().inflate(70), q -> q.mode() == dbcport.Fighter.CITIZEN).forEach(net.minecraft.world.entity.Entity::discard); }); }; shoot(c, "say" + n, 0, 66, pos, at); each = null; System.out.println("[DBC-TEST] says " + n + " " + kind + " " + tall); n++;
			}
			return;
		}
		Vec3 cross = new Vec3(cx + 6 + 50 * 7, 68, cz + 6 + 50 * 7); s.runCommand("gamemode creative @p"); s.runCommand("effect give @p minecraft:invisibility infinite 0 true"); s.runOnServer(m -> { var pl = PlaythroughTest.player(m); pl.getAbilities().flying = true; pl.onUpdateAbilities(); }); s.runCommand("tp @p " + (cross.x - 4) + " 84 " + (cross.z - 4)); c.waitTicks(300); System.out.println("[DBC-TEST] people here: " + s.computeOnServer(m -> { var pl = PlaythroughTest.player(m); return pl.level().getEntitiesOfClass(dbcport.Fighter.class, pl.getBoundingBox().inflate(64), f -> f.mode() == dbcport.Fighter.CITIZEN).size(); }));
		if (want("t2")) { DoubleFunction<Vec3> at = k -> cross.add(-14 + k * 0.05, 2, -7), pos = k -> cross.add(12 - k * 0.03, 5.5, 9); settle(c, pos, at, 20); shoot(c, "t2", 0, 90, pos, at); }
		if (want("t3")) for (int n = 0; n < 3; n++) {
			int skip = n; int id = s.computeOnServer(m -> { var pl = PlaythroughTest.player(m); var l = pl.level().getEntitiesOfClass(dbcport.Fighter.class, pl.getBoundingBox().inflate(50), f -> f.mode() == dbcport.Fighter.CITIZEN && f.getDeltaMovement().horizontalDistance() > 0.05); l.sort(java.util.Comparator.comparingDouble(f -> f.distanceToSqr(pl))); return l.isEmpty() ? -1 : l.get(Math.min(skip * 2, l.size() - 1)).getId(); }); if (id < 0) { System.out.println("[DBC-TEST] nobody walks"); c.waitTicks(40); n--; continue; }
			var seen = new java.util.HashMap<Integer, Vec3>(); Vec3 v = c.computeOnClient(m -> { var e = m.level.getEntity(id); return Vec3.directionFromRotation(0, e.getYRot()); }); Vec3 side = new Vec3(-v.z, 0, v.x);
			DoubleFunction<Vec3> who = k -> seen.computeIfAbsent((int) k, q -> { var e = net.minecraft.client.Minecraft.getInstance().level.getEntity(id); return e == null ? seen.values().iterator().next() : e.position(); }), at = k -> who.apply(k).add(0, 1.1, 0), pos = k -> who.apply(k).add(v.scale(3.6)).add(side.scale(1.6)).add(0, 1.7, 0);
			settle(c, pos, at, 1); shoot(c, "t3" + n, 0, 55, pos, at);
		}
		if (want("t4")) {
			int id = s.computeOnServer(m -> { var pl = PlaythroughTest.player(m); var f = pl.level().getEntitiesOfClass(dbcport.Fighter.class, pl.getBoundingBox().inflate(60), q -> q.mode() == dbcport.Fighter.CITIZEN).getFirst(); pl.removeAllEffects(); pl.getAbilities().flying = false; pl.onUpdateAbilities(); var d = f.getLookAngle(); pl.teleportTo(f.getX() + d.x * 4, f.getY(), f.getZ() + d.z * 4);
				try { var w = dbcport.Fighter.class.getDeclaredField("walk"); w.setAccessible(true); var k = dbcport.Town.class.getDeclaredMethod("talk", net.minecraft.server.level.ServerPlayer.class, dbcport.Fighter.class, w.getType()); k.setAccessible(true); k.invoke(null, pl, f, w.get(f)); } catch (ReflectiveOperationException e) { throw new RuntimeException(e); } return f.getId(); });
			c.waitTicks(6); Vec3 a = c.computeOnClient(m -> m.level.getEntity(id).position()), b = c.computeOnClient(m -> m.player.position()), half = a.lerp(b, 0.5); c.getInput().lookAt((float) Math.toDegrees(Math.atan2(-(a.x - b.x), a.z - b.z)), 0F);
			Vec3 q = a.subtract(b).normalize(), side = new Vec3(-q.z, 0, q.x); System.out.println("[DBC-TEST] talks: " + s.computeOnServer(m -> ((dbcport.Fighter) PlaythroughTest.player(m).level().getEntity(id)).kind()));
			DoubleFunction<Vec3> at = k -> half.add(0, 1.2, 0), pos = k -> half.add(side.scale(4.2 - k * 0.01)).add(0, 1.8, 0); settle(c, pos, at, 8); shoot(c, "t4", 0, 55, pos, at);
		}
		if (want("t5")) { s.runCommand("time set 13500"); s.runCommand("gamemode creative @p"); s.runCommand("effect give @p minecraft:invisibility infinite 0 true"); s.runOnServer(m -> { var pl = PlaythroughTest.player(m); pl.getAbilities().flying = true; pl.onUpdateAbilities(); }); s.runCommand("tp @p " + (cross.x - 4) + " 84 " + (cross.z - 4)); c.waitTicks(100); DoubleFunction<Vec3> at = k -> cross.add(-14, 2, -7 + k * 0.03), pos = k -> cross.add(11 - k * 0.04, 4.5, 8); settle(c, pos, at, 20); shoot(c, "t5", 0, 70, pos, at); }
	}

	/** The user's own hair and hood as long as nothing has changed them; the mod's hair in the forms that have their own. */
	private static void mine(PlayerData x) { if (x.race < 3) x.hair = x.state == 0 && x.mode == 0 ? -1 : 0; }
	private static void become(TestServerContext s, int race, java.util.function.Consumer<PlayerData> f) { PlaythroughTest.become(s, race, x -> { f.accept(x); mine(x); }); }
	private static void hero(TestServerContext s) { PlaythroughTest.hero(s); PlaythroughTest.edit(s, Film::mine); }
	private static Vec3 o;
	private static Vec3 p(double x, double y, double z) { return o.add(x, y, z); }
	private static void home(ClientGameTestContext c, TestServerContext s, float yaw) { s.runCommand("tp @p " + o.x + " " + o.y + " " + o.z + " " + yaw + " 0"); c.waitTicks(4); c.getInput().lookAt(yaw, 0F); c.waitTicks(4); }

	private static void floor(ClientGameTestContext c, TestServerContext s, BlockPos arena) {
		s.runCommand("execute in minecraft:overworld run tp @p " + (arena.getX() + 21.5) + " 200 " + (arena.getZ() + 21.5)); c.waitTicks(60);
		int y = s.computeOnServer(m -> player(m).level().getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, arena.getX() + 21, arena.getZ() + 12)); boolean aside = List.of("film7", "film8", "film9", "film11").contains(String.valueOf(System.getenv("DBC_PART"))); o = new Vec3(arena.getX() + (aside ? 9.5 : 21.5), y, arena.getZ() + 12.5); System.out.println("[DBC-TEST] stage " + o);
		s.runCommand("kill @e[type=dbcport:fighter]"); s.runCommand("gamemode survival @p"); hero(s); bag(s); home(c, s, 0F); hud(c, false); c.waitTicks(60);
	}
	private static final StringBuilder LOG = new StringBuilder();
	private static void log(String n) { try { Files.createDirectories(OUT); Files.writeString(OUT.resolve(n + ".tsv"), LOG); LOG.setLength(0); } catch (java.io.IOException e) { throw new RuntimeException(e); } }
	/** Films in real time: takeScreenshot waits a game tick for every picture, so its films run 2.5 times too fast. Here the pictures are saved while the game goes on. */
	private static final java.util.concurrent.Semaphore ROOM = new java.util.concurrent.Semaphore(48);
	private static final java.util.concurrent.ExecutorService SAVER = java.util.concurrent.Executors.newFixedThreadPool(6, r -> { Thread t = new Thread(r, "film"); t.setDaemon(true); return t; });
	private static void size(ClientGameTestContext c, int w, int h) { c.runOnClient(m -> { m.getWindow().setWidth(w); m.getWindow().setHeight(h); m.gameRenderer.resize(w, h); }); }
	private static void real(ClientGameTestContext c, String name, int from, int ticks, DoubleFunction<Vec3> pos, DoubleFunction<Vec3> at) {
		scene = name; try { Files.createDirectories(OUT.resolve(name)); } catch (java.io.IOException e) { throw new RuntimeException(e); }
		for (int i = from; i < from + ticks; i++) {
			int k = i; tick = i;
			c.runOnClient(m -> {
				if (pos != null) { FilmCamera.to = pos.apply(k + 1); FilmCamera.fromAt = at.apply(k); FilmCamera.toAt = at.apply(k + 1); m.options.setCameraType(CameraType.THIRD_PERSON_BACK); FilmCamera.from = pos.apply(k); }
				for (float d : k % 2 == 0 ? new float[] {0F, 2 / 3F} : new float[] {1 / 3F}) {
					var dt = net.fabricmc.fabric.mixin.client.gametest.screenshot.DeltaTrackerDefaultValueAccessor.create(d); m.gameRenderer.update(dt); m.gameRenderer.extract(dt, true); m.gameRenderer.render(); com.mojang.blaze3d.systems.RenderSystem.getDevice().createCommandEncoder().submit();
					Path f = OUT.resolve(name).resolve(String.format("%05d.png", (int) Math.round((k + d) * 1.5))); ROOM.acquireUninterruptibly();
					net.minecraft.client.Screenshot.takeScreenshot(m.gameRenderer.mainRenderTarget(), img -> SAVER.execute(() -> { try (img) { img.writeToFile(f); } catch (java.io.IOException e) { e.printStackTrace(); } finally { ROOM.release(); } }));
				}
			});
			c.waitTick();
		}
		scene = null;
	}
	private static void saved(ClientGameTestContext c) { for (int i = 0; i < 600 && ROOM.availablePermits() < 48; i++) { c.waitTick(); try { Thread.sleep(20); } catch (InterruptedException e) { throw new RuntimeException(e); } } System.out.println("[DBC-TEST] pictures still open " + (48 - ROOM.availablePermits())); }
	/** Written by the client's own tick: asking the server in between would let the game run ahead of the camera. */
	private static volatile String rec; private static volatile double lastZ; private static volatile int lastKaio, clock; private static boolean listening;
	private static void record(String n) {
		if (!listening) { listening = true; net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents.END_CLIENT_TICK.register(m -> { String q = rec; if (q == null || m.player == null) return; PlayerData d = DbcPort.get(m.player); Vec3 v = m.player.position(); lastZ = v.z; lastKaio = d.kaio; clock++; LOG.append(q).append('\t').append(tick).append('\t').append(clock).append('\t').append(v.z).append('\t').append(v.y).append('\t').append(d.body).append('\t').append(d.maxBody()).append('\t').append(d.kaio).append('\t').append(d.state).append('\t').append(d.ki).append('\n'); }); }
		clock = 0; tick = 0; rec = n;
	}
	/** Kaioken step by step on Super Saiyan Blue until the body gives out; every tick's real Body goes into kaio20.tsv. */
	private static void kaio20(ClientGameTestContext c, TestServerContext s) {
		become(s, 1, x -> { x.god = 3; x.state = Formulas.SSB; x.kaioSkill = 10; x.release = 60; }); home(c, s, 0F); edit(s, PlayerData::fill); c.waitTicks(30);
		var pos = (DoubleFunction<Vec3>) t -> { double a = Math.toRadians(8 + 26 * Math.cos(t / 95)); return p(Math.sin(a) * 5.6, 1.35, Math.cos(a) * 5.6); }; var at = still(p(0, 1.3, 0)); settle(c, pos, at, 5); edit(s, PlayerData::fill);
		size(c, W, H); record("kaio20");
		int t = 0; real(c, "kaio20", t, 14, pos, at); t += 14;
		for (int n = 0; n < 6; n++) { c.getInput().holdKey(DbcPortClient.KAIOKEN); real(c, "kaio20", t, 23, pos, at); t += 23; c.getInput().releaseKey(DbcPortClient.KAIOKEN); real(c, "kaio20", t, 5, pos, at); t += 5; }
		while (t < 1200 && lastKaio > 0) { real(c, "kaio20", t, 4, pos, at); t += 4; }
		real(c, "kaio20", t, 60, pos, at); rec = null; saved(c); log("kaio20"); PlayerData d = data(s); System.out.println("[DBC-TEST] ok: film kaio20 ticks " + t + " body " + d.body + " of " + d.maxBody() + " alive " + s.computeOnServer(m -> player(m).isAlive()));
	}
	/** The same course three times from a standstill: elytra with rockets, flying, flying with the dash. Half pictures, to go one above the other. */
	private static void race(ClientGameTestContext c, TestServerContext s) {
		int x = (int) o.x, z = (int) o.z + 60, len = 200; s.runCommand("tp @p " + x + " 220 " + (z + len / 2)); go(c, s, new Vec3(x + 0.5, 220, z + len / 2), 9);
		int y = s.computeOnServer(m -> { int h = 0; for (int a = -30; a <= 30; a += 3) for (int b = -10; b <= len + 30; b += 3) h = Math.max(h, player(m).level().getHeight(Heightmap.Types.MOTION_BLOCKING, x + a, z + b)); return h; }) + 22;
		s.runCommand("fill " + (x - 3) + " " + y + " " + (z - 5) + " " + (x + 3) + " " + y + " " + z + " minecraft:smooth_quartz");
		for (int g : new int[] {z + 1, z + len}) { int w = g == z + 1 ? 6 : 12, up = g == z + 1 ? 9 : 16, lo = g == z + 1 ? 0 : -14; for (int b = lo; b <= up; b++) for (int a = -w; a <= w; a++) if (Math.abs(a) >= w - 1 || b >= up - 1 || lo < 0 && b <= lo + 1) s.runCommand("setblock " + (x + a) + " " + (y + b) + " " + g + " minecraft:" + ((a + b & 1) == 0 ? "white" : "black") + "_concrete"); }
		int w0 = W, h0 = H; W = 1080; H = 960; size(c, W, H);
		for (String n : new String[] {"elytra", "fly", "dash"}) {
			become(s, 1, q -> { q.fly = n.equals("elytra") ? 0 : 10; q.release = 50; }); s.runCommand("clear @p"); s.runCommand("item replace entity @p armor.chest with minecraft:" + (n.equals("elytra") ? "elytra" : "air")); if (n.equals("elytra")) s.runCommand("item replace entity @p weapon.mainhand with minecraft:firework_rocket 64");
			view(c, CameraType.THIRD_PERSON_BACK); s.runCommand("tp @p " + (x + 0.5) + " " + (y + 1) + " " + (z - 0.5) + " 0 0"); c.waitTicks(4); c.getInput().lookAt(0F, n.equals("elytra") ? -3F : 0F); c.waitTicks(60); edit(s, PlayerData::fill);
			int end = -1; record(n);
			int t = 0; real(c, n, t, 20, null, null); t += 20; // GO at tick 20
			if (n.equals("elytra")) { c.getInput().holdKey(k -> k.keyUp); c.getInput().holdKey(k -> k.keySprint); real(c, n, t, 2, null, null); t += 2; for (int q = 0; q < 12 && !c.computeOnClient(m -> m.player.isFallFlying()); q++) { c.getInput().holdKey(k -> k.keyJump); real(c, n, t, 2, null, null); t += 2; c.getInput().releaseKey(k -> k.keyJump); real(c, n, t, 2, null, null); t += 2; } System.out.println("[DBC-TEST] glides " + c.computeOnClient(m -> m.player.isFallFlying()) + " at " + t); }
			else { c.getInput().holdKey(DbcPortClient.FLY); real(c, n, t, 1, null, null); t++; c.getInput().releaseKey(DbcPortClient.FLY); c.getInput().holdKey(k -> k.keyUp); real(c, n, t, 4, null, null); t += 4; if (n.equals("dash")) c.getInput().holdKey(k -> k.keySprint); }
			while (t < (n.equals("fly") ? 220 : 400) && (end < 0 || t < end + 24)) { if (end < 0 && lastZ >= z + len) end = t; if (n.equals("elytra")) c.getInput().holdKey(k -> k.keyUse); real(c, n, t, 1, null, null); t++; if (n.equals("elytra")) c.getInput().releaseKey(k -> k.keyUse); real(c, n, t, 13, null, null); t += 13; }
			if (n.equals("fly") && end < 0) { while (t < 900 && lastZ < z + len) { tick = t; c.waitTick(); t++; } end = t; } rec = null; saved(c); c.getInput().releaseKey(k -> k.keySprint); c.getInput().releaseKey(k -> k.keyUp); s.runOnServer(m -> dbcport.StoryAccess.clear(player(m))); System.out.println("[DBC-TEST] ok: film race " + n + " ticks " + (end - 20));
			s.runCommand("tp @p " + (x + 0.5) + " " + (y + 1) + " " + (z - 3.5) + " 0 0"); c.waitTicks(20);
		}
		W = w0; H = h0; LOG.append("course\t0\t0\t").append(z).append('\t').append(y).append('\n'); log("race");
	}
	/** The wind in the hair: standing, flying, dashing, stopping, seen from the side; then a ki blast that follows an opponent who runs away, with and without the lock. */
	private static void windy(ClientGameTestContext c, TestServerContext s) {
		int w0 = W, h0 = H; W = H = 540; size(c, W, H); int x = (int) o.x, z = (int) o.z; String[] look = {"classic1", "classic6", "long", "tall", "ss3", "mine", "minessj", "miness3", "miness4"};
		for (int n = 0; n < look.length; n++) {
			int style = n; if (!want(look[n])) continue; int zz = z + 40 + n; PlaythroughTest.become(s, 1, q -> { q.fly = 10; q.release = 50; q.hair = style == 0 ? 0 : style == 1 ? 5 : style == 2 ? 6 + 2 : style >= 5 ? 91 : 6; if (style == 3 || style == 6) q.state = 1; if (style == 7) q.state = 6; if (style == 8) q.state = 14; if (style == 4) q.state = 6; });
			s.runCommand("fill " + (x - 2) + " 219 " + (zz - 2) + " " + (x + 2) + " 219 " + (zz + 2) + " minecraft:smooth_quartz"); s.runCommand("tp @p " + (x + 0.5) + " 220 " + (zz + 0.5) + " 0 0"); c.waitTicks(4); c.getInput().lookAt(0F, 0F); c.waitTicks(50); edit(s, PlayerData::fill);
			DoubleFunction<Vec3> at = t -> { var m = net.minecraft.client.Minecraft.getInstance().player; return (t <= tick ? new Vec3(m.xo, m.yo, m.zo) : m.position()).add(0, 1.55, 0); }, pos = t -> at.apply(t).add(2.6, 0.35, 0.5);
			settle(c, pos, at, 5); int t = 0; real(c, look[n], t, 50, pos, at); t += 50; System.out.println("[DBC-TEST] wind standing " + wind(c));
			c.getInput().holdKey(DbcPortClient.FLY); real(c, look[n], t, 1, pos, at); t++; c.getInput().releaseKey(DbcPortClient.FLY); c.getInput().holdKey(k -> k.keyUp); real(c, look[n], t, 45, pos, at); t += 45; System.out.println("[DBC-TEST] wind flying " + wind(c));
			c.getInput().holdKey(k -> k.keySprint); real(c, look[n], t, 40, pos, at); t += 40; System.out.println("[DBC-TEST] wind dashing " + wind(c)); c.getInput().releaseKey(k -> k.keySprint); c.getInput().releaseKey(k -> k.keyUp); real(c, look[n], t, 25, pos, at); saved(c); s.runOnServer(m -> { }); c.waitTicks(5);
		}
		for (int n = 0; n < 2; n++) if (want("zap" + (n + 2))) { // lightning: half the power, then fully charged
			int st = 5 + n, zz = z + 60 + n * 5; PlaythroughTest.become(s, 1, q -> { q.release = 25; q.hair = 91; q.state = st; }); s.runCommand("fill " + (x - 2) + " 219 " + (zz - 2) + " " + (x + 2) + " 219 " + (zz + 2) + " minecraft:smooth_quartz"); s.runCommand("tp @p " + (x + 0.5) + " 220 " + (zz + 0.5) + " 0 0"); c.waitTicks(4); c.getInput().lookAt(0F, 0F); c.waitTicks(30); edit(s, PlayerData::fill);
			Vec3 foot = new Vec3(x + 0.5, 220, zz + 0.5); DoubleFunction<Vec3> at = t -> foot.add(0, 1.15, 0), pos = t -> foot.add(1.2, 1.7, 3.6); settle(c, pos, at, 5); real(c, "zap" + (n + 2), 0, 30, pos, at); edit(s, q -> { q.fill(); q.release = q.maxRelease(); }); c.waitTicks(3); real(c, "zap" + (n + 2), 30, 40, pos, at); saved(c); System.out.println("[DBC-TEST] ok: film lightning " + st);
		}
		if (want("menu")) { W = 1280; H = 720; size(c, W, H); PlaythroughTest.become(s, 1, q -> q.hair = 91); view(c, CameraType.FIRST_PERSON); c.waitTicks(10); c.runOnClient(m -> m.gui.setScreen(new dbcport.client.HairScreen(new dbcport.client.CharacterScreen()))); c.waitTicks(10); c.takeScreenshot("hair-menu"); c.runOnClient(m -> m.gui.setScreen(null)); c.waitTicks(3); }
		if (want("homing")) {
			W = 960; H = 540; size(c, W, H); PlaythroughTest.become(s, 1, q -> q.release = 50); float[] left = new float[2];
			Vec3 stage = o; o = new Vec3(x + 0.5, 220, z + 90.5); s.runCommand("tp @p " + o.x + " 221 " + o.z); c.waitTicks(20); s.runCommand("fill " + (x - 20) + " 219 " + (z + 84) + " " + (x + 34) + " 219 " + (z + 122) + " minecraft:smooth_quartz");
			for (int k = 0; k < 2; k++) {
				String n = k == 0 ? "homing" : "straight"; home(c, s, 0F); edit(s, PlayerData::fill); PlaythroughTest.dummy(s, 22); c.waitTicks(10); if (k == 0) { c.getInput().pressKey(DbcPortClient.LOCK); c.waitTicks(4); if (c.computeOnClient(m -> dbcport.client.LockOn.target()) == null) throw new AssertionError("nobody to lock on to"); }
				float was = PlaythroughTest.hogHealth(s); var pos = still(p(-7, 9, -6)); var at = still(p(4, 0.5, 13)); settle(c, pos, at, 5); int t = 0; real(c, n, t, 6, pos, at); t += 6; c.getInput().holdKey(DbcPortClient.BLAST);
				while (t < 60) { real(c, n, t, 1, pos, at); t++; c.getInput().releaseKey(DbcPortClient.BLAST); s.runCommand("execute as @e[tag=dummy] at @s run tp @s ~0.45 ~ ~"); }
				left[k] = was - PlaythroughTest.hogHealth(s); System.out.println("[DBC-TEST] ki blast " + n + " took " + left[k]); saved(c); if (k == 0) c.getInput().pressKey(DbcPortClient.LOCK); c.waitTicks(5);
			}
			o = stage; if (left[0] <= 0) throw new AssertionError("the blast did not follow"); if (left[1] > 0) throw new AssertionError("the blast followed without a lock");
		}
		W = w0; H = h0;
	}
	private static String wind(ClientGameTestContext c) { return c.computeOnClient(m -> { try { var a = Class.forName("dbcport.client.Looks").getDeclaredMethod("look", net.minecraft.world.entity.player.Player.class, float.class); a.setAccessible(true); var l = a.invoke(null, m.player, 1F); var b = l.getClass().getDeclaredMethod("wind"); b.setAccessible(true); return String.valueOf(b.invoke(l)); } catch (ReflectiveOperationException e) { throw new RuntimeException(e); } }); }
	/** One fighter in front of the player, who looks at them and stands still. */
	private static Fighter foe(ClientGameTestContext c, TestServerContext s, String kind, double z) {
		s.runCommand("kill @e[type=dbcport:fighter]"); s.runOnServer(m -> StoryAccess.clear(player(m))); c.waitTicks(26);
		Fighter g = s.computeOnServer(m -> { Fighter f = Fighter.spawn(player(m), kind, p(0, 0, z)); f.setup(kind.equals("CellMax") && z == 14 ? Fighter.ENEMY : Fighter.FRIEND, -1, 1000000, 10, null); f.setNoAi(true); f.setYRot(180); f.setYHeadRot(180); f.yBodyRot = 180; return f; }); c.waitTicks(4); return g;
	}
	/** Super Hero's two new forms, transforming for real, and Ultra Instinct. */
	private static void heroes(ClientGameTestContext c, TestServerContext s) {
		Object[][] q = {{"beast", 2, Formulas.PATH_BEAST, dbcport.Forms.BEAST_KNOWN}, {"orange", 3, Formulas.PATH_ORANGE, dbcport.Forms.ORANGE_KNOWN}};
		for (Object[] k : q) if (want((String) k[0])) {
			become(s, (int) k[1], x -> { x.path = (int) k[2]; x.flags = (int) k[3]; x.release = 60; }); home(c, s, 0F); c.waitTicks(30);
			var pos = orbit(p(0, 1, 0), 5.6, 0.2, -24, 0.45); var at = still(p(0, 1.3, 0)); settle(c, pos, at, 5); c.getInput().holdKey(DbcPortClient.ASCEND); shoot(c, k[0] + "0", 0, DbcPort.ASCEND_TICKS + 8, pos, at); c.getInput().releaseKey(DbcPortClient.ASCEND); shoot(c, k[0] + "0", DbcPort.ASCEND_TICKS + 8, 44, pos, at); System.out.println("[DBC-TEST] ok: film " + k[0] + " " + data(s).mode);
			edit(s, PlayerData::fill); var near = orbit(p(0, 1.5, 0), 3.0, 0.1, 40, -1.1); settle(c, near, still(p(0, 1.6, 0)), 4); shoot(c, k[0] + "1", 0, 60, near, still(p(0, 1.6, 0)));
		}
		if (want("instinct")) for (int i = 0; i < 3; i++) {
			int n = i; become(s, 1, x -> { x.god = 3; x.levels[dbcport.Skills.ULTRA_INSTINCT] = 3; x.path = Formulas.PATH_INSTINCT; x.release = 60; }); home(c, s, 0F); edit(s, x -> { x.body = x.maxBody() / 10; x.mode = 3 + n; }); c.waitTicks(30); var pos = orbit(p(0, 1, 0), 5.0, 0.3, -30, 1.0); settle(c, pos, still(p(0, 1.25, 0)), 4); shoot(c, "instinct" + i, 0, 56, pos, still(p(0, 1.25, 0))); System.out.println("[DBC-TEST] ok: film instinct " + data(s).mode);
		}
		if (want("instinct3")) { become(s, 1, x -> { x.god = 3; x.levels[dbcport.Skills.ULTRA_INSTINCT] = 3; x.path = Formulas.PATH_INSTINCT; x.release = 60; x.mode = 5; x.tech = 0; x.techs = -1; x.attrs = new int[] {100, 100, 100, 100, 10, 200}; }); foe(c, s, "Jiren", 7); edit(s, x -> { x.body = x.maxBody() / 10; x.mode = 5; }); fire(c, s, "instinct3", 0, 7); }
	}
	/** Charges attack n in a picture from the side, lets go and watches it leave. */
	private static void fire(ClientGameTestContext c, TestServerContext s, String name, int n, double d) {
		edit(s, x -> { x.tech = n; x.techs = -1; x.ki = x.maxKi(); }); home(c, s, 0F); int cast = dbcport.Tech.of(data(s), n).castTicks() + 4, wait = Math.max(0, cast - (TALL && name.startsWith("atk") ? 17 : 40)), show = cast - wait, after = TALL && name.startsWith("atk") ? 25 : 38;
		Vec3 side = p(-(d * 1.3 + 4.5), 1.6 + d * 0.15, d / 2 - 0.5), aim = p(0, d > 10 ? 3 : 1.6, d / 2 - 0.2); DoubleFunction<Vec3> start = orbit(p(0, 1, 0), 4.6, 0.6, -58, -0.35), pos = t -> t < show - 8 ? start.apply(t) : glide(start.apply(show - 8), side, 14).apply(t - show + 8), at = t -> t < show - 8 ? p(0, 1.25, 0.5) : glide(p(0, 1.25, 0.5), aim, 14).apply(t - show + 8); settle(c, pos, at, 5); c.getInput().holdKey(DbcPortClient.WAVE); c.waitTicks(wait); shoot(c, name, 0, show, pos, at); c.getInput().releaseKey(DbcPortClient.WAVE); shoot(c, name, show, after, pos, at); c.waitTicks(40);
	}
	private static void supers(ClientGameTestContext c, TestServerContext s) {
		s.runCommand("gamemode survival @p");
		for (int n : new int[] {22, 24, 25, 27, 28, 29, 30, 31}) if (want("super" + n)) { become(s, 1, x -> { x.techs = -1; x.state = 1; x.release = 60; x.attrs = new int[] {100, 100, 100, 100, 10, 200}; }); double d = n == 28 || n == 24 ? 4.5 : 6.5; foe(c, s, "Raditz", d); fire(c, s, "super" + n, n, d); System.out.println("[DBC-TEST] ok: film " + n + " " + dbcport.Tech.of(data(s), n).name()); }
	}
	private static void monsters(ClientGameTestContext c, TestServerContext s) {
		String[] big = {"SlugGiant", "VegetaApe", "BabyApe", "Janemba", "Hirudegarn", "CellMax"};
		for (int i = 0; i < big.length; i++) if (want("big" + i)) { become(s, 1, x -> { }); home(c, s, 0F); foe(c, s, big[i], 7); var pos = glide(p(1.8, 1.2, -5.4), p(3.4, 2.4, -6.8), 48); settle(c, pos, still(p(0, 4.0, 6)), 5); shoot(c, "big" + i, 0, 48, pos, still(p(0, 4.0, 6))); }
		if (want("max0")) { become(s, 1, x -> { }); home(c, s, 0F); foe(c, s, "CellMax", 8); var pos = glide(p(2.2, 0.6, -3.4), p(3.8, 2.8, -9.5), 70); var at = glide(p(0.4, 3.0, 8), p(0, 4.4, 7), 60); settle(c, pos, at, 5); shoot(c, "max0", 0, 76, pos, at); }
		if (want("max1")) { become(s, 2, x -> { x.path = Formulas.PATH_BEAST; x.flags = dbcport.Forms.BEAST_KNOWN; x.mode = dbcport.Forms.BEAST; x.release = 60; x.attrs = new int[] {100, 100, 1000, 100, 10, 200}; }); home(c, s, 0F); Fighter f = foe(c, s, "CellMax", 14); var pos = glide(p(2.6, 1.5, -5.0), p(3.6, 2.2, -7.0), 70); var at = still(p(0.3, 3.4, 9)); settle(c, pos, at, 5); s.runOnServer(m -> f.charge(0)); shoot(c, "max1", 0, 60, pos, at); s.runOnServer(m -> f.setNoAi(true)); c.waitTicks(20); }
		if (want("max2")) { become(s, 2, x -> { x.path = Formulas.PATH_BEAST; x.flags = dbcport.Forms.BEAST_KNOWN; x.mode = dbcport.Forms.BEAST; x.release = 60; x.techs = -1; x.attrs = new int[] {100, 100, 100, 100, 10, 200}; }); foe(c, s, "CellMax", 12); fire(c, s, "max2", 20, 12); }
		String[] ice = {"Freeza1", "Freeza2", "Freeza3", "Freeza4", "Freeza5", "Freeza6", "MechaFreeza", "FreezaGolden"};
		for (int i = 0; i < ice.length; i++) if (want("ice" + i)) { become(s, 1, x -> { }); foe(c, s, ice[i], 3); s.runCommand("tp @p " + o.x + " " + o.y + " " + (o.z - 9)); c.waitTicks(3); var pos = orbit(p(0, 1, 3), 5.0, 0.2, 158, 1.1); settle(c, pos, still(p(0, 1.35, 3)), 4); shoot(c, "ice" + i, 0, 38, pos, still(p(0, 1.35, 3))); }
	}
	private static void pad(ClientGameTestContext c, TestServerContext s) {
		if (TALL) { W = 1080; H = 860; } c.getInput().resizeWindow(W, H); c.waitTicks(5); PadTest.plug(c); PadTest.ready(s); hud(c, true); view(c, CameraType.THIRD_PERSON_BACK); s.runCommand("effect give @p minecraft:saturation 1000 5 true"); c.waitTicks(20);
		home(c, s, 0F); PadTest.stick(c, 0, 0, -0.8); shoot(c, "pad0", 0, 12, null, null); PadTest.stick(c, 2, -0.45, 0); shoot(c, "pad0", 12, 26, null, null); PadTest.stick(c, 0, 0, 0); PadTest.stick(c, 2, 0, 0); c.waitTicks(5);
		home(c, s, 0F); foe(c, s, "Cell4", 11); c.getInput().lookAt(0F, 6F); PadTest.set(c, dbcport.client.Pad.RT, true); shoot(c, "pad1", 0, 18, null, null); PadTest.set(c, dbcport.client.Pad.SOUTH, true); shoot(c, "pad1", 18, 66, null, null); PadTest.set(c, dbcport.client.Pad.SOUTH, false); shoot(c, "pad1", 84, 30, null, null); PadTest.set(c, dbcport.client.Pad.RT, false); c.waitTicks(40); s.runCommand("kill @e[type=dbcport:fighter]");
		edit(s, PlayerData::fill); home(c, s, 0F); PadTest.set(c, dbcport.client.Pad.LT, true); shoot(c, "pad2", 0, 14, null, null); PadTest.set(c, dbcport.client.Pad.NORTH, true); shoot(c, "pad2", 14, DbcPort.ASCEND_TICKS + 6, null, null); PadTest.set(c, dbcport.client.Pad.NORTH, false); shoot(c, "pad2", DbcPort.ASCEND_TICKS + 20, 24, null, null); PadTest.set(c, dbcport.client.Pad.LT, false); c.waitTicks(5); System.out.println("[DBC-TEST] ok: film pad state " + data(s).state);
		home(c, s, 180F); PadTest.set(c, dbcport.client.Pad.SOUTH, true); shoot(c, "pad3", 0, 1, null, null); PadTest.set(c, dbcport.client.Pad.SOUTH, false); shoot(c, "pad3", 1, 1, null, null); PadTest.set(c, dbcport.client.Pad.SOUTH, true); shoot(c, "pad3", 2, 32, null, null); System.out.println("[DBC-TEST] ok: film pad flight " + s.computeOnServer(m -> dbcport.Flight.mode(player(m)))); PadTest.set(c, dbcport.client.Pad.SOUTH, false); PadTest.set(c, dbcport.client.Pad.LB, true); PadTest.stick(c, 0, 0, -1); shoot(c, "pad3", 34, 50, null, null); PadTest.set(c, dbcport.client.Pad.LB, false); PadTest.stick(c, 0, 0, 0); c.waitTicks(5);
		PadTest.set(c, dbcport.client.Pad.BACK, true); shoot(c, "pad4", 0, 3, null, null); PadTest.set(c, dbcport.client.Pad.BACK, false); shoot(c, "pad4", 3, 9, null, null); for (int i = 0; i < 4; i++) { PadTest.set(c, dbcport.client.Pad.DOWN, true); shoot(c, "pad4", 12 + i * 9, 2, null, null); PadTest.set(c, dbcport.client.Pad.DOWN, false); shoot(c, "pad4", 14 + i * 9, 7, null, null); }
	}
	/** Every Ki attack, for the guide. FILM names numbers: atk0,atk2 ... */
	private static void attacks(ClientGameTestContext c, TestServerContext s) {
		// The Gammas' ray gun, near: both attacks from the side and from the player's own eyes, and the Gammas with theirs
		if (want("gun")) { for (int n : new int[] {dbcport.Tech.GAMMA_BLASTER, dbcport.Tech.SUPER_GAMMA}) for (int v = 0; v < 2; v++) { become(s, 1, x -> { x.techs = -1; x.state = 0; x.release = 60; x.attrs = new int[] {100, 100, 100, 100, 10, 200}; }); foe(c, s, "Raditz", 7); edit(s, x -> { x.tech = n; x.ki = x.maxKi(); }); home(c, s, 0F);
				String at = "gun" + (n - dbcport.Tech.GAMMA_BLASTER) + v; DoubleFunction<Vec3> pos = still(p(-2.6, 1.9, 2.0)), to = still(p(-0.1, 1.35, 0.6)); hud(c, v == 1); if (v == 0) settle(c, pos, to, 5); else { view(c, CameraType.FIRST_PERSON); c.waitTicks(5); } c.getInput().holdKey(DbcPortClient.WAVE); c.waitTicks(dbcport.Tech.of(data(s), n).castTicks()); shoot(c, at, 0, 4, v == 0 ? pos : null, v == 0 ? to : null); c.getInput().releaseKey(DbcPortClient.WAVE); shoot(c, at, 4, 14, v == 0 ? pos : null, v == 0 ? to : null); c.waitTicks(420); }
			for (int i = 1; i < 3; i++) { String at = "gun2" + i; Fighter g = foe(c, s, "Gamma" + i, 7); s.runOnServer(m -> { g.setup(Fighter.ENEMY, -1, 1000000, 1, null); g.setNoAi(false); g.charge(0); }); DoubleFunction<Vec3> pos = still(p(-2.8, 1.9, 4.4)), to = still(p(0, 1.3, 6.4)); settle(c, pos, to, 12); shoot(c, at, 0, 30, pos, to); } }
		for (int n = 0; n < dbcport.Tech.COUNT; n++) if ((n < dbcport.Tech.CUSTOM || n >= dbcport.Tech.MORE) && want("atk" + n)) { int k = n; become(s, 1, x -> { x.techs = -1; x.state = 0; x.release = 60; x.attrs = new int[] {100, 100, 100, 100, 10, 200}; }); double d = List.of(24, 26, 28, 19).contains(k) ? 4.5 : 6.5; foe(c, s, "Raditz", d); fire(c, s, "atk" + k, k, d); System.out.println("[DBC-TEST] ok: film attack " + k); }
	}
	private static void tapped(ClientGameTestContext c, String name, int at, net.minecraft.client.KeyMapping k) { c.getInput().holdKey(k); shoot(c, name, at, 2, null, null); c.getInput().releaseKey(k); }
	/** Flying step by step and the skills one can see, for the guide. The bars on the screen stay visible. */
	private static void howto(ClientGameTestContext c, TestServerContext s) {
		s.runCommand("gamemode survival @p"); s.runCommand("effect give @p minecraft:saturation 1000 5 true"); c.getInput().resizeWindow(W, H); c.waitTicks(5); hud(c, true); view(c, CameraType.THIRD_PERSON_BACK); s.runCommand("team add film"); s.runCommand("team modify film nametagVisibility never"); s.runCommand("team join film @e[type=dbcport:fighter]"); var jump = c.computeOnClient(m -> m.options.keyJump); var up = c.computeOnClient(m -> m.options.keyUp); var sneak = c.computeOnClient(m -> m.options.keyShift); var run = c.computeOnClient(m -> m.options.keySprint);
		if (want("hfly")) {
			become(s, 1, x -> { x.release = 0; x.fly = 5; x.attrs = new int[] {100, 100, 100, 100, 100, 100}; }); edit(s, x -> x.release = 0); home(c, s, 180F); c.waitTicks(20); hud(c, true);
			c.getInput().holdKey(DbcPortClient.RELEASE); shoot(c, "hf0", 0, 90, null, null); c.getInput().releaseKey(DbcPortClient.RELEASE); edit(s, x -> { x.release = 50; x.ki = x.maxKi(); }); c.waitTicks(20);
			shoot(c, "hf1", 0, 16, null, null); c.getInput().holdKey(jump); shoot(c, "hf1", 16, 1, null, null); c.getInput().releaseKey(jump); shoot(c, "hf1", 17, 1, null, null); c.getInput().holdKey(jump); shoot(c, "hf1", 18, 2, null, null); c.getInput().releaseKey(jump); shoot(c, "hf1", 20, 36, null, null); System.out.println("[DBC-TEST] ok: film flight " + s.computeOnServer(m -> dbcport.Flight.mode(player(m))));
			c.getInput().holdKey(jump); shoot(c, "hf2", 0, 34, null, null); c.getInput().releaseKey(jump); shoot(c, "hf2", 34, 10, null, null); c.getInput().holdKey(sneak); shoot(c, "hf2", 44, 24, null, null); c.getInput().releaseKey(sneak); shoot(c, "hf2", 68, 8, null, null);
			c.getInput().holdKeyFor(jump, 40); c.getInput().holdKey(up); shoot(c, "hf3", 0, 40, null, null); c.getInput().holdKey(run); shoot(c, "hf3", 40, 50, null, null); c.getInput().releaseKey(run); c.getInput().releaseKey(up); edit(s, x -> x.ki = 0); shoot(c, "hf4", 0, 50, null, null); c.waitTicks(80); edit(s, PlayerData::fill);
		}
		// Lock on and Instant Transmission from over the shoulder, so the player does not hide the enemy
		if (want("hlock")) {
			become(s, 1, x -> { for (int i = 0; i < dbcport.Skills.COUNT; i++) if (i != dbcport.Skills.GOD_FORM && i != dbcport.Skills.ULTRA_INSTINCT) x.setSkill(i, dbcport.Skills.max(i)); x.release = 100; x.attrs = new int[] {100, 100, 100, 1000, 100, 100}; });
			foe(c, s, "Raditz", 6); home(c, s, 4F); hud(c, true); var pos = still(p(-3.4, 3.0, -6.4)); var at = still(p(0.1, 1.0, 2.6)); settle(c, pos, at, 5);
			var right = c.computeOnClient(m -> m.options.keyRight); shoot(c, "sk6", 0, 12, pos, at); c.getInput().holdKey(DbcPortClient.LOCK); shoot(c, "sk6", 12, 2, pos, at); c.getInput().releaseKey(DbcPortClient.LOCK); shoot(c, "sk6", 14, 10, pos, at); c.getInput().holdKey(right); shoot(c, "sk6", 24, 8, pos, at); c.getInput().releaseKey(right); shoot(c, "sk6", 32, 14, pos, at);
			edit(s, PlayerData::fill); s.runCommand("tp @p " + o.x + " " + o.y + " " + o.z + " 0 0"); c.waitTicks(12); shoot(c, "sk17", 0, 14, pos, at); c.getInput().holdKey(DbcPortClient.INSTANT); shoot(c, "sk17", 14, 2, pos, at); c.getInput().releaseKey(DbcPortClient.INSTANT); shoot(c, "sk17", 16, 28, pos, at); c.getInput().pressKey(DbcPortClient.LOCK); s.runCommand("kill @e[type=dbcport:fighter]"); c.waitTicks(10); System.out.println("[DBC-TEST] ok: film lock on");
		}
		if (want("hskill")) {
			java.util.function.Consumer<PlayerData> all = x -> { for (int i = 0; i < dbcport.Skills.COUNT; i++) if (i != dbcport.Skills.GOD_FORM && i != dbcport.Skills.ULTRA_INSTINCT) x.setSkill(i, dbcport.Skills.max(i)); x.release = 100; x.attrs = new int[] {100, 100, 100, 1000, 100, 100}; };
			become(s, 1, all); foe(c, s, "Raditz", 40); home(c, s, 0F); hud(c, true); view(c, CameraType.THIRD_PERSON_BACK); c.waitTicks(10); c.getInput().holdKey(jump); shoot(c, "sk1", 0, 50, null, null); c.getInput().releaseKey(jump); c.waitTicks(40);
			edit(s, PlayerData::fill); home(c, s, 0F); s.runCommand("kill @e[type=dbcport:fighter]"); c.getInput().holdKey(up); c.getInput().holdKey(run); shoot(c, "sk2", 0, 34, null, null); c.getInput().releaseKey(run); c.getInput().releaseKey(up); c.waitTicks(20);
			edit(s, x -> { x.fill(); x.ki = x.maxKi() / 4; }); home(c, s, 0F); c.getInput().holdKey(sneak); c.waitTicks(45); shoot(c, "sk7", 0, 60, null, null); c.getInput().releaseKey(sneak);
			for (int w = 1; w < 3; w++) { int q = w; edit(s, x -> { x.fill(); x.weapon = q; }); home(c, s, 0F); c.waitTicks(10); hud(c, false); var pos = orbit(p(0, 1, 0), 4.2, 0.3, -40, 0.5); settle(c, pos, still(p(0, 1.2, 0)), 4); for (int i = 0; i < 4; i++) { c.getInput().pressKey(o -> o.keyAttack); shoot(c, "sk15" + (w == 1 ? "a" : "b"), i * 10, 10, pos, still(p(0, 1.2, 0))); } }
			hud(c, true); view(c, CameraType.FIRST_PERSON); edit(s, x -> x.weapon = 0); c.waitTicks(5); c.getInput().pressKey(DbcPortClient.SKILLS); c.waitTicks(8); shoot(c, "skmenu", 0, 40, null, null); c.setScreen(() -> null); c.waitTicks(3); c.getInput().pressKey(DbcPortClient.SHEET); c.waitTicks(8); shoot(c, "sksheet", 0, 40, null, null); c.setScreen(() -> null); hud(c, false);
			int[][] f = {{dbcport.Forms.MYSTIC, 0}, {dbcport.Forms.DESTROYER, 1}, {3, 2}}; for (int[] k : f) { become(s, 1, x -> { all.accept(x); x.god = 3; x.levels[dbcport.Skills.ULTRA_INSTINCT] = 3; x.release = 60; }); home(c, s, 0F); edit(s, x -> { x.mode = k[0]; if (k[1] == 2) x.body = x.maxBody() / 10; }); c.waitTicks(20); var pos = orbit(p(0, 1, 0), 4.6, 0.3, -25, 1.0); settle(c, pos, still(p(0, 1.25, 0)), 4); shoot(c, "skform" + k[1], 0, 44, pos, still(p(0, 1.25, 0))); }
		}
	}
	/** Whis's three new lessons on Beerus's planet: the ki to punch back, the bed, the lap with the grips. */
	private static void lessons(ClientGameTestContext c, TestServerContext s) {
		s.runCommand("gamemode survival @p"); hero(s); c.runOnClient(m -> { m.options.renderDistance().set(20); m.options.broadcastOptions(); }); s.runOnServer(m -> dbcport.Worlds.travel(player(m), dbcport.Worlds.TO_BEERUS)); c.waitTicks(100); s.runCommand("effect give @p minecraft:saturation 1000 5 true"); int from = dbcport.Masters.LESSON;
		s.runCommand("execute as @p at @s run tp @s 0.5 131 26.5"); c.waitTicks(80); c.getInput().resizeWindow(W, H); c.waitTicks(5); bag(s);
		if (want("deflect")) {
			c.getInput().lookAt(0F, 0F); c.waitTicks(3); teach(c, from + 8); c.waitTicks(6); hud(c, true); int[] rest = {0}; Vec3 me = c.computeOnClient(m -> m.player.position()); var pos = glide(me.add(2.4, 2.3, -5.4), me.add(2.0, 2.0, -4.8), 200); var at = still(me.add(0, 1.2, 3)); settle(c, pos, at, 10);
			for (int i = 0; i < 200; i++) {
				Vec3 b = s.computeOnServer(m -> { var p = player(m); return p.level().getEntitiesOfClass(dbcport.KiProjectile.class, p.getBoundingBox().inflate(2.6), k -> !(k.getOwner() instanceof net.minecraft.server.level.ServerPlayer)).stream().findFirst().map(net.minecraft.world.entity.Entity::position).orElse(null); }); rest[0]--;
				if (b != null && rest[0] <= 0) { rest[0] = 16; look(c, b); c.getInput().pressKey(o -> o.keyAttack); } edit(s, x -> x.body = x.maxBody()); shoot(c, "deflect", i, 1, pos, at); if (rest[0] == 16 && b != null) System.out.println("[DBC-TEST] ok: film punch " + i + " " + b.subtract(me) + " " + s.computeOnServer(m -> dbcport.Training.progress(player(m)) + " swing " + player(m).isSwinging()));
			}
			System.out.println("[DBC-TEST] ok: film deflect " + s.computeOnServer(m -> dbcport.Training.progress(player(m)))); teach(c, dbcport.Masters.NO_LESSON); c.waitTicks(80);
		}
		if (want("bed")) {
			bag(s); teach(c, from + 7); c.waitTicks(20); hud(c, true); s.runCommand("execute as @p at @s run tp @s 0.5 150 -49.5 180 25"); c.waitTicks(10); view(c, CameraType.THIRD_PERSON_BACK); int at = 0;
			for (int i = 0; i < 11; i++) {
				BlockPos b = s.computeOnServer(m -> { for (BlockPos q : BlockPos.betweenClosed(-4, 149, -56, 4, 149, -50)) if (player(m).level().getBlockState(q).is(net.minecraft.world.level.block.Blocks.WOOL.brown())) return q.immutable(); return null; }); if (b == null) break;
				s.runCommand("execute as @p at @s run tp @s " + (b.getX() + 0.5) + " 150 " + (b.getZ() + 1.8)); c.waitTicks(3); look(c, Vec3.atCenterOf(b).add(0, 0.5, 0)); c.waitTicks(2); shoot(c, "bed", at, 5, null, null); c.getInput().pressMouse(com.mojang.blaze3d.platform.InputConstants.MOUSE_BUTTON_RIGHT); shoot(c, "bed", at + 5, 9, null, null); at += 14;
			}
			System.out.println("[DBC-TEST] ok: film bed " + s.computeOnServer(m -> dbcport.Training.progress(player(m))));
			s.runCommand("execute as @p at @s run tp @s 0.5 150 -51.5 180 40"); c.waitTicks(4); int[] low = {0}; for (int i = 0; i < 150 && low[0] < 24; i++) { boolean soon = s.computeOnServer(m -> { var p = player(m); return DbcPort.get(p).body < DbcPort.get(p).maxBody(); }); if (soon || low[0] > 0) low[0]++; shoot(c, "sleeper", i, 1, null, null); }
			teach(c, dbcport.Masters.NO_LESSON); c.waitTicks(60);
		}
		if (want("lap")) {
			bag(s); s.runCommand("execute as @p at @s run tp @s 0.5 131 26.5"); c.waitTicks(20); teach(c, from + 6); s.runCommand("execute as @p at @s run tp @s -20 131 46.5 -90 0"); c.waitTicks(30); c.getInput().lookAt(-90F, 4F); view(c, CameraType.THIRD_PERSON_BACK); hud(c, true); c.getInput().holdKey(o -> o.keyUp); c.getInput().holdKey(o -> o.keySprint); shoot(c, "lap", 0, 90, null, null); c.getInput().releaseKey(o -> o.keySprint); c.getInput().releaseKey(o -> o.keyUp); System.out.println("[DBC-TEST] ok: film lap " + s.computeOnServer(m -> dbcport.Training.progress(player(m)))); teach(c, dbcport.Masters.NO_LESSON);
		}
	}
	private static void teach(ClientGameTestContext c, int arg) { c.runOnClient(m -> net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking.send(new dbcport.ActionPayload(dbcport.ActionPayload.MASTER, arg))); c.waitTicks(4); }
	/** The original's two mini-games, on the film's own clock, and the shadow. */
	private static void games(ClientGameTestContext c, TestServerContext s) {
		s.runCommand("gamemode survival @p"); c.getInput().resizeWindow(W, H); c.waitTicks(5); hud(c, false); view(c, CameraType.FIRST_PERSON); home(c, s, 0F); FilmCamera.clock = System.currentTimeMillis();
		if (want("boxing")) {
			c.setScreen(dbcport.client.AirBoxingScreen::new); c.waitTicks(3); int[] rest = {0}; each = i -> c.runOnClient(m -> { var g = (dbcport.client.AirBoxingScreen) m.gui.screen(); if (rest[0]-- <= 0) for (var k : g.keys) if (k.x <= -106 && k.x > -119) { g.direction(k.id); rest[0] = 4; break; } });
			shoot(c, "boxing", 0, 200, null, null); each = null; System.out.println("[DBC-TEST] ok: film boxing " + c.computeOnClient(m -> ((dbcport.client.AirBoxingScreen) m.gui.screen()).score)); c.setScreen(() -> null); c.waitTicks(5);
		}
		if (want("focus")) {
			c.setScreen(dbcport.client.ConcentrationScreen::new); c.waitTicks(3); each = i -> { if (i % 11 == 6) c.runOnClient(m -> { var g = (dbcport.client.ConcentrationScreen) m.gui.screen(); for (var b : g.balls) if (b.type == 1) { boolean fresh = !picked.contains(b); if (fresh) { picked.add(b); g.pick(b); break; } } }); };
			shoot(c, "focus", 0, 120, null, null); each = null; System.out.println("[DBC-TEST] ok: film focus " + c.computeOnClient(m -> ((dbcport.client.ConcentrationScreen) m.gui.screen()).score)); c.setScreen(() -> null); c.waitTicks(5);
		}
		FilmCamera.clock = 0;
		if (want("shadow")) {
			become(s, 1, x -> { x.release = 60; }); home(c, s, 0F); hud(c, true); c.runOnClient(m -> net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking.send(new dbcport.ActionPayload(dbcport.ActionPayload.TRAIN, dbcport.MiniGames.arg(dbcport.MiniGames.SHADOW, 0, 0)))); c.waitTicks(10); view(c, CameraType.THIRD_PERSON_BACK);
			Vec3[] cam = {p(-5.5, 1.9, 1.5), p(-5.5, 1.9, 1.5), p(0, 1, 1.5), p(0, 1, 1.5)}; settle(c, still(cam[0]), still(cam[2]), 3);
			for (int i = 0; i < 130; i++) {
				Vec3 e = s.computeOnServer(m -> { var p = player(m); return p.level().getEntitiesOfClass(Fighter.class, p.getBoundingBox().inflate(30), k -> k.kind().equals("TrainingShadow")).stream().findFirst().map(net.minecraft.world.entity.Entity::getEyePosition).orElse(null); }); Vec3 me = c.computeOnClient(m -> m.player.position()); int k = i;
				if (e != null) { look(c, e); Vec3 mid = me.add(e.add(0, -1.6, 0)).scale(0.5), away = e.subtract(me).horizontal(); if (away.length() > 0.3) { away = away.normalize(); Vec3 a = new Vec3(-away.z, 0, away.x).scale(5.2), b = a.scale(-1); if (mid.add(b).distanceTo(cam[1]) < mid.add(a).distanceTo(cam[1])) a = b; cam[0] = cam[1]; cam[2] = cam[3]; cam[1] = cam[1].lerp(mid.add(a).add(0, 1.8, 0), 0.10); cam[3] = cam[3].lerp(mid.add(0, 1.0, 0), 0.25); } }
				edit(s, x -> { x.body = x.maxBody(); x.stamina = x.maxStamina(); }); if (i % 7 == 0) c.getInput().pressKey(o -> o.keyAttack); Vec3 p0 = cam[0], p1 = cam[1], a0 = cam[2], a1 = cam[3]; shoot(c, "shadow", i, 1, q -> p0.lerp(p1, q - k), q -> a0.lerp(a1, q - k));
			}
			System.out.println("[DBC-TEST] ok: film shadow");
		}
	}
	/** The gravity room: the machine's page, the punches, the laps, and the drone from the side and through the player's eyes. */
	private static void room(ClientGameTestContext c, TestServerContext s, BlockPos at) {
		s.runCommand("gamemode survival @p"); hero(s); bag(s); s.runCommand("effect give @p minecraft:saturation 1000 5 true"); edit(s, x -> { x.attrs = new int[] {400, 400, 400, 400, 1000, 400}; x.fill(); }); Vec3 mid = new Vec3(at.getX() + 0.5, at.getY() - 1, at.getZ() + 0.5); c.getInput().resizeWindow(W, H); c.waitTicks(5);
		s.runOnServer(m -> player(m).teleportTo(mid.x + 3.2, mid.y, mid.z)); c.waitTicks(20); look(c, Vec3.atCenterOf(at)); view(c, CameraType.FIRST_PERSON); hud(c, true); c.waitTicks(5);
		shoot(c, "gr1", 0, 14, null, null); c.getInput().pressMouse(com.mojang.blaze3d.platform.InputConstants.MOUSE_BUTTON_RIGHT); shoot(c, "gr1", 14, 26, null, null); c.clickScreenButton("Right for me"); shoot(c, "gr1", 40, 50, null, null);
		System.out.println("[DBC-TEST] ok: film pull " + s.computeOnServer(m -> dbcport.Worlds.gravity(player(m)))); c.clickScreenButton("Punches"); c.waitTicks(5); hud(c, false);
		s.runOnServer(m -> player(m).teleportTo(mid.x + 4.5, mid.y, mid.z + 1)); c.waitTicks(5); c.getInput().lookAt(-60F, 0F); Vec3 me = mid.add(4.5, 0, 1);
		var pos = orbit(me.add(0, 1.3, 0), 3.4, 0.3, 75, 0.45); var see = still(me.add(0, 1.0, 0)); settle(c, pos, see, 10);
		for (int i = 0; i < 110; i++) { if (i % 9 == 0) c.getInput().pressKey(o -> o.keyAttack); shoot(c, "gr2", i, 1, pos, see); } System.out.println("[DBC-TEST] ok: film punches " + lesson(s));
		gym(c, 1); s.runOnServer(m -> player(m).teleportTo(mid.x + 5.5, mid.y, mid.z)); c.waitTicks(8); Vec3[] a = {me, me}; pos = still(mid.add(-6.2, 3.4, 5.2)); settle(c, pos, still(me.add(0, 1, 0)), 8); c.getInput().holdKey(o -> o.keyUp); c.getInput().holdKey(o -> o.keySprint);
		for (int i = -20; i < 120; i++) {
			Vec3 q = c.computeOnClient(m -> m.player.position()); double w = Math.atan2(q.z - mid.z, q.x - mid.x) + 0.45; look(c, new Vec3(mid.x + Math.cos(w) * 5.6, q.y + 1.6, mid.z + Math.sin(w) * 5.6)); a[0] = a[1]; a[1] = a[1].lerp(q.add(0, 1, 0), 0.3); Vec3 a0 = a[0], a1 = a[1]; int k = i; if (i < 0) c.waitTick(); else shoot(c, "gr3", i, 1, pos, t -> a0.lerp(a1, t - k));
		}
		c.getInput().releaseKey(o -> o.keySprint); c.getInput().releaseKey(o -> o.keyUp); System.out.println("[DBC-TEST] ok: film laps " + lesson(s));
		gym(c, 2); s.runOnServer(m -> player(m).teleportTo(mid.x + 4.5, mid.y, mid.z)); c.waitTicks(8); Vec3[] v = {null, null, null, null}; int rest = 0, eyes = -1, over = 0;
		for (int i = 0; i < 1400 && over < 30; i++) {
			Vec3 b = s.computeOnServer(m -> { var p = player(m); return p.level().getEntitiesOfClass(dbcport.KiProjectile.class, p.getBoundingBox().inflate(3), k -> !(k.getOwner() instanceof net.minecraft.server.level.ServerPlayer)).stream().findFirst().map(net.minecraft.world.entity.Entity::position).orElse(null); });
			Vec3 e = c.computeOnClient(m -> m.level.getEntitiesOfClass(net.minecraft.world.entity.Display.ItemDisplay.class, m.player.getBoundingBox().inflate(14)).stream().findFirst().map(net.minecraft.world.entity.Entity::position).orElse(null)); Vec3 q = c.computeOnClient(m -> m.player.position());
			rest--; if (b != null && rest <= 0 && b.distanceTo(q.add(0, 1.6, 0)) < 2.6) { rest = 14; look(c, b); c.getInput().pressKey(o -> o.keyAttack); } else if (e != null && rest < 6) look(c, e); edit(s, x -> x.body = x.maxBody());
			if (e != null) { Vec3 d = e.subtract(q).horizontal().normalize(), side = new Vec3(-d.z, 0, d.x), to = q.add(d.scale(-2.6)).add(side.scale(1.7)).add(0, 2.1, 0), on = q.add(e).scale(0.5).add(0, 0.6, 0); if (v[1] == null) { v[1] = to; v[3] = on; } v[0] = v[1]; v[2] = v[3]; v[1] = v[1].lerp(to, 0.12); v[3] = v[3].lerp(on, 0.2); }
			if (v[1] == null) { c.waitTick(); continue; } Vec3 p0 = v[0] == null ? v[1] : v[0], p1 = v[1], a0 = v[2] == null ? v[3] : v[2], a1 = v[3]; int k = i, done = lesson(s);
			if (i < 200) { shoot(c, "gr4", i, 1, t -> p0.lerp(p1, t - k), t -> a0.lerp(a1, t - k)); continue; }
			if (i == 200) { view(c, CameraType.FIRST_PERSON); hud(c, true); } if (done < 0) over++; if (eyes < 0 && (done >= 9 || done < 0)) eyes = i; if (eyes < 0) c.waitTick(); else shoot(c, "gr5", i - eyes, 1, null, null);
		}
		System.out.println("[DBC-TEST] ok: film drone " + lesson(s) + " tp " + data(s).tp);
	}
	private static void gym(ClientGameTestContext c, int n) { c.runOnClient(m -> net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking.send(new dbcport.ActionPayload(dbcport.ActionPayload.GRAVITY, -1 - n))); c.waitTicks(4); }
	private static final java.util.Set<Object> picked = new java.util.HashSet<>();
	/** The planet from the air, from below, and Whis's lesson. */
	private static void planet(ClientGameTestContext c, TestServerContext s) {
		hero(s); s.runCommand("gamemode spectator @p"); hud(c, false); c.runOnClient(m -> { m.options.renderDistance().set(24); m.options.simulationDistance().set(5); m.options.broadcastOptions(); }); s.runOnServer(m -> dbcport.Worlds.travel(player(m), dbcport.Worlds.TO_BEERUS)); c.waitTicks(60);
		for (int i = 0; i < 60 && !s.computeOnServer(m -> { var l = player(m).level(); for (int x = -144; x <= 144; x += 16) for (int z = -144; z <= 144; z += 16) if (!l.hasChunk(x >> 4, z >> 4) || l.getBlockState(new BlockPos(x, 129, z)).isAir()) return false; return true; }); i++) c.waitTicks(20);
		s.runCommand("execute in dbcport:beerus_planet run tp @p 0 178 20"); view(c, CameraType.FIRST_PERSON); for (int i = 0; i < 60 && !c.computeOnClient(m -> { for (int x = -9; x <= 9; x++) for (int z = -9; z <= 9; z++) if (!m.level.getChunkSource().hasChunk(x, z)) return false; return true; }); i++) { c.waitTicks(20); try { Thread.sleep(200); } catch (InterruptedException e) { throw new RuntimeException(e); } }
		Vec3 mid = new Vec3(0, 175, 0); far(c, "bp0", orbit(mid, 285, 60, 25, 0.35), still(mid.add(0, 5, 0)), 80); far(c, "bp1", orbit(new Vec3(0, 200, -20), 120, 25, -40, 0.5), still(new Vec3(0, 205, -20)), 70); far(c, "bp2", glide(new Vec3(200, 10, 200), new Vec3(190, 90, 215), 70), still(new Vec3(0, 95, 0)), 70); far(c, "bp3", glide(new Vec3(35, 142, 75), new Vec3(-10, 155, 55), 66), still(new Vec3(0, 172, -20)), 66);
		Vec3 whis = s.computeOnServer(m -> { var l = player(m).level().getEntitiesOfClass(Fighter.class, player(m).getBoundingBox().inflate(120), f -> f.kind().equals("whismaster")); return l.isEmpty() ? null : l.getFirst().position(); }); System.out.println("[DBC-TEST] film whis " + whis); if (whis != null) { s.runCommand("gamemode survival @p"); s.runCommand("execute as @p at @s run tp @s " + whis.x + " " + whis.y + " " + (whis.z + 3)); c.waitTicks(20); c.getInput().lookAt(180F, 0F); far(c, "bp4", orbit(whis.add(0, 1, 1.5), 6.5, 0.8, 60, 0.6), still(whis.add(0, 1.3, 1.5)), 60); }
	}
	/** Everything the user may share: the drawn world, West City and Beerus's planet, with nothing of the original in the picture. */
	private static void own(ClientGameTestContext c, TestServerContext s) {
		s.runCommand("gamemode spectator @p"); hud(c, false); c.runOnClient(m -> { m.options.renderDistance().set(24); m.options.simulationDistance().set(5); m.options.broadcastOptions(); });
		Vec3 city = new Vec3(-15831, 68, -4331);
		if (want("ct0") || want("ct1") || want("ct2") || want("ct3") || want("ct4")) {
			go(c, s, city.add(231, 150, 231), 11); Vec3 dome = city.add(231, 14, 225);
			far(c, "ct0", orbit(city.add(231, 20, 231), 290, 110, 20, 0.35), still(city.add(231, 10, 231)), 84); far(c, "ct1", orbit(dome, 92, 34, -35, 0.8), still(dome), 84);
			far(c, "ct2", glide(city.add(353.5, 6, 300), city.add(353.5, 6, 120), 84), t -> city.add(353.5, 9, 280 - t * 2.2 - 60), 80); far(c, "ct3", glide(city.add(231.5, 12, 310), city.add(231.5, 7, 266), 80), still(city.add(231.5, 14, 240)), 76); far(c, "ct4", glide(city.add(240, 9.6, 231.5), city.add(224, 9.6, 231.5), 60), still(city.add(190, 8.6, 231.5)), 56);
		}
		// Five kinds of land out of the drawing
		int[][] land = {{-12500, 4250}, {-1250, -13500}, {9000, -7500}, {12500, 2250}, {-9750, 12500}};
		for (int i = 0; i < land.length; i++) { if (!want("ld" + i)) continue; int x = land[i][0], z = land[i][1]; go(c, s, new Vec3(x, 200, z), 9); int y = s.computeOnServer(m -> { int h = 0; for (int a = -90; a <= 90; a += 6) for (int b = -90; b <= 90; b += 6) h = Math.max(h, player(m).level().getHeight(Heightmap.Types.MOTION_BLOCKING, x + a, z + b)); return h; }); far(c, "ld" + i, glide(new Vec3(x - 45, y + 26, z + 60), new Vec3(x + 25, y + 18, z + 10), 70), still(new Vec3(x + 80, y - 22, z - 110)), 66); }
		if (want("bp0") || want("bp1") || want("bp2") || want("bp3")) { s.runOnServer(m -> DbcPort.set(player(m), DbcPort.get(player(m)).copy())); planet(c, s); }
	}
	/** Puts the player there and waits until the land for that many chunks around has been made and drawn. */
	private static void go(ClientGameTestContext c, TestServerContext s, Vec3 v, int r) {
		s.runCommand("execute as @p at @s run tp @s " + v.x + " " + v.y + " " + v.z); view(c, CameraType.FIRST_PERSON);
		for (int i = 0; i < 120 && !c.computeOnClient(m -> { int a = (int) v.x >> 4, b = (int) v.z >> 4; for (int x = -r; x <= r; x++) for (int z = -r; z <= r; z++) if (!m.level.getChunkSource().hasChunk(a + x, b + z)) return false; return true; }); i++) { c.waitTicks(20); try { Thread.sleep(200); } catch (InterruptedException e) { throw new RuntimeException(e); } } c.waitTicks(60);
	}
	private static void far(ClientGameTestContext c, String name, DoubleFunction<Vec3> pos, DoubleFunction<Vec3> at, int ticks) {
		if (!want(name)) return; settle(c, pos, at, 20); for (int i = 0; i < 40 && !c.computeOnClient(m -> m.levelRenderer.hasRenderedAllSections()); i++) { c.waitTicks(10); try { Thread.sleep(300); } catch (InterruptedException e) { throw new RuntimeException(e); } } shoot(c, name, 0, ticks, pos, at);
	}

	private static void stage(ClientGameTestContext c, TestServerContext s, BlockPos arena) {
		floor(c, s, arena);
		if (want("wave")) {
			become(s, 1, x -> { x.tech = 0; x.techs = -1; x.attrs = new int[] {100, 100, 100, 100, 10, 200}; }); home(c, s, 0F);
			DoubleFunction<Vec3> pos = t -> t < 66 ? orbit(p(0, 1, 0), 4.4, 0.4, -62, -0.3).apply(t) : glide(orbit(p(0, 1, 0), 4.4, 0.4, -62, -0.3).apply(66), p(far(-8, -10), 2.6, 2.5), 34).apply(t - 66), at = t -> t < 66 ? p(0, 1, 0.4) : glide(p(0, 1, 0.4), p(0, 1.2, far(7, 2.4)), 30).apply(t - 66);
			settle(c, pos, at, 5); c.getInput().holdKey(DbcPortClient.WAVE); shoot(c, "wave", 0, 66, pos, at); c.getInput().releaseKey(DbcPortClient.WAVE); shoot(c, "wave", 66, len(44, 60), pos, at); c.waitTicks(30);
		}
		if (want("wave2") && TALL) {
			s.runCommand("kill @e[type=dbcport:fighter]"); become(s, 1, x -> { x.tech = 0; x.techs = -1; x.attrs = new int[] {100, 100, 100, 100, 10, 200}; }); edit(s, PlayerData::fill); home(c, s, 0F);
			var back = glide(p(1.1, 2.4, -4.6), p(1.4, 3.0, -6.2), 110); var ahead = still(p(0, 1.6, 9)); settle(c, back, ahead, 5); c.getInput().holdKey(DbcPortClient.WAVE); shoot(c, "wave2", 0, 66, back, ahead); c.getInput().releaseKey(DbcPortClient.WAVE); shoot(c, "wave2", 66, 34, back, ahead); c.waitTicks(30);
		}
		if (want("forms")) {
			int[] f = {1, 5, 6, 14, 9, 10}; for (int i = 0; i < f.length; i++) { int st = f[i]; become(s, 1, x -> { x.god = 3; x.state = st; x.release = 60; }); home(c, s, 0F); c.waitTicks(30); var pos = orbit(p(0, 1.0, 0), far(4.6, 5.4), 0.3, -25, far(1.2, 1.0)); settle(c, pos, still(p(0, 1.25, 0)), 4); shoot(c, "form" + i, 0, len(42, 50), pos, still(p(0, 1.25, 0))); }
		}
		if (want("kaio")) {
			int[] f = {0, 1, 10}; for (int i = 0; i < f.length; i++) { int st = f[i]; become(s, 1, x -> { x.god = 3; x.state = st; x.kaio = 3; x.kaioSkill = 10; x.release = 60; }); home(c, s, 0F); edit(s, PlayerData::fill); c.waitTicks(30); var pos = orbit(p(0, 1.0, 0), far(5.2, 6.4), 0.4, 28, far(-1.1, -0.8)); settle(c, pos, still(p(0, 1.35, 0)), 4); shoot(c, "kaio" + i, 0, len(44, 72), pos, still(p(0, 1.35, 0))); }
		}
		if (want("whis")) {
			s.runCommand("kill @e[type=dbcport:fighter]");
			become(s, 1, x -> { }); home(c, s, 0F); s.runOnServer(m -> StoryAccess.trio(player(m), "Whis", "Beerus", "FreezaGolden")); c.waitTicks(20); hud(c, false); s.runCommand("tp @p " + o.x + " " + o.y + " " + (o.z - 7)); c.waitTicks(5);
			for (int i = 0; i < 3; i++) { double x = (i - 1) * 1.6; var pos = glide(p(x + 1.0, 1.5, -0.9), p(x - 0.6, 1.7, -0.5), len(50, 72)); settle(c, pos, still(p(x, far(0.95, 1.7), 3.4)), 4); shoot(c, "gods" + i, 0, len(50, 72), pos, still(p(x, far(0.95, 1.7), 3.4))); }
			s.runOnServer(m -> StoryAccess.clear(player(m)));
		}
		if (want("train")) {
			story(s, "beerus", at("beerus", "whis1"), false); view(c, CameraType.FIRST_PERSON); hud(c, true); c.waitTicks(3); c.getInput().pressKey(DbcPortClient.STORY); c.waitForScreen(StoryScreen.class); c.waitTicks(4); shoot(c, "story", 0, 70, null, null); c.setScreen(() -> null); hud(c, false);
		}
		if (want("fuse")) {
			become(s, 1, x -> { x.levels[0] = 0; }); edit(s, x -> { x.setSkill(0, 10); x.fuseRest = 0; }); home(c, s, 0F); dbcport.FusionAccess.luck(1); Fighter g = s.computeOnServer(m -> dbcport.FusionAccess.resident(player(m), "gokumaster", p(0, 0, 3))); c.waitTicks(6); look(c, g); c.waitTicks(4);
			var pos = orbit(p(far(-0.6, 0), 1, far(0.4, 1.4)), far(5.4, 8.4), 0.7, far(28, 62), -0.25); settle(c, pos, still(p(far(-0.6, 0), 0.95, far(0.4, 1.4))), 4); look(c, g); c.waitTicks(2); c.getInput().pressKey(DbcPortClient.FUSE); c.waitTicks(1); each = i -> { if (i < 71) s.runOnServer(m -> dbcport.FusionAccess.hold(player(m), 72 - i)); }; shoot(c, "fuse", 0, 96, pos, still(p(far(-0.6, 0), 0.95, far(0.4, 1.4)))); each = null;
			System.out.println("[DBC-TEST] ok: film fused " + data(s).fuse); edit(s, x -> { x.state = 1; x.fill(); }); c.waitTicks(30); Vec3 at = c.computeOnClient(m -> m.player.position()).add(0, 1.2, 0); c.getInput().lookAt(0F, 0F); c.waitTicks(3); var turn = orbit(at, far(4.2, 5.4), 0.2, -30, far(1.1, 0.7)); settle(c, turn, still(at), 4); shoot(c, "fused", 0, len(56, 90), turn, still(at));
			edit(s, x -> { x.fuse = 0; x.fuseTime = 0; x.fuseRest = 0; }); s.runCommand("kill @e[type=dbcport:fighter]");
		}
		if (want("cast")) {
			s.runCommand("kill @e[type=dbcport:fighter]");
			become(s, 1, x -> { }); s.runCommand("tp @p " + o.x + " " + o.y + " " + (o.z - 8)); c.waitTicks(5); s.runOnServer(m -> StoryAccess.line(player(m), List.of("Freeza1", "Cell4", "BuuKid", "Hit", "Jiren", "GokuBlackRose", "DBSBroly4", "Raditz", "Nappa", "Vegeta", "Ginyu", "BuuFat", "KingPiccolo", "Zamasu_fused"))); c.waitTicks(20);
			var pos = glide(p(far(-4.5, -6), far(1.9, 2.4), far(-7, -11)), p(far(4.5, 6), far(2.1, 2.6), far(-7, -11)), len(96, 170)); DoubleFunction<Vec3> at = t -> pos.apply(t).multiply(1, 0, 1).add(0, o.y + 1.2, 6); settle(c, pos, at, 5); shoot(c, "cast", 0, len(96, 170), pos, at); s.runOnServer(m -> StoryAccess.clear(player(m)));
		}
		if (want("fly")) {
			become(s, 1, x -> { x.fly = 10; x.state = 1; x.release = 60; }); view(c, CameraType.THIRD_PERSON_BACK); s.runCommand("tp @p " + o.x + " " + (o.y + 26) + " " + o.z + " 200 0"); c.getInput().lookAt(200F, 4F); c.waitTicks(1); c.getInput().pressKey(DbcPortClient.FLY); c.waitTicks(4); c.getInput().holdKeyFor(k -> k.keyJump, 12); c.waitTicks(20);
			c.getInput().holdKey(k -> k.keyUp); shoot(c, "fly", 0, 24, null, null); c.getInput().holdKey(k -> k.keySprint); shoot(c, "fly", 24, len(60, 170), null, null); c.getInput().releaseKey(k -> k.keySprint); c.getInput().releaseKey(k -> k.keyUp); c.getInput().pressKey(DbcPortClient.FLY); c.waitTicks(3);
		}
		if (want("shenron")) {
			s.runCommand("time set " + len(12750, 12300)); become(s, 1, x -> { }); home(c, s, 0F); c.waitTicks(20); s.runOnServer(m -> dbcport.DragonBallsAccess.call(player(m), "Dragon", 2)); c.waitTicks(6); var pos = glide(p(6, 3, far(-33, -31)), p(-6, 6, far(-28, -27)), len(90, 170)); var at = glide(p(0, far(11, 16), 3), p(0, far(13, 17), 3), len(90, 170)); settle(c, pos, at, 6); shoot(c, "shenron", 0, len(90, 170), pos, at); s.runOnServer(m -> StoryAccess.clear(player(m)));
		}
	}

	/** Every building on the drawn map and in the other worlds, for the video that shows them all. */
	private static void sights(ClientGameTestContext c, TestServerContext s, java.util.Map<String, BlockPos> m) {
		s.runCommand("gamemode spectator @p"); hud(c, false); c.runOnClient(q -> { q.options.renderDistance().set(24); q.options.simulationDistance().set(5); q.options.broadcastOptions(); }); System.out.println("[DBC-TEST] sites " + m);
		String over = "minecraft:overworld", namek = "dbcport:namek", other = "dbcport:other_world";
		if (want("gh")) { Vec3 v = Vec3.atLowerCornerOf(m.get("goku_house")).add(18, 5, 19.5); to(c, s, over, v.add(0, 30, 0), 9); far(c, "gh", orbit(v, 33, 13, 200, 0.7), still(v), 96); }
		if (want("kh")) { Vec3 v = Vec3.atLowerCornerOf(m.get("kame_house")).add(28.5, 11, 28); to(c, s, over, v.add(0, 30, 0), 9); far(c, "kh", orbit(v, 46, 15, 205, 0.7), still(v), 96); }
		if (want("ca")) { Vec3 v = Vec3.atLowerCornerOf(m.get("cell_arena")).add(21.5, 4, 21.5); to(c, s, over, v.add(0, 40, 0), 9); far(c, "ca", orbit(v, 44, 20, 30, 0.7), still(v), 96); }
		if (want("bs")) { Vec3 v = Vec3.atLowerCornerOf(m.get("babidi_ship")).add(14.5, 62, 22.5); to(c, s, over, v.add(0, 30, 0), 9); far(c, "bs", orbit(v, 30, 13, 40, 0.7), still(v), 96); }
		if (want("lk0") || want("lk1")) { Vec3 v = new Vec3(78, 212, 42); to(c, s, over, v, 11); far(c, "lk0", glide(new Vec3(168, 88, 150), new Vec3(172, 238, 146), 96), glide(new Vec3(78, 110, 42), v, 90), 104); far(c, "lk1", orbit(v, 84, 27, 210, 0.55), still(v), 96); }
		// The rooms of Capsule Corp (tools/make_west_city.py has their places)
		if (want("cg") || want("ch") || want("cl") || want("ck")) { Vec3 v = new Vec3(-15831, 68, -4331); to(c, s, over, v.add(231, 60, 225), 9);
			far(c, "cg", glide(v.add(194.5, 2.9, 229.5), v.add(193, 2.6, 221), 84), still(v.add(185.5, 1.0, 225.5)), 80); far(c, "ch", glide(v.add(269.5, 2.7, 227.5), v.add(271.5, 2.3, 222.5), 84), still(v.add(281, 1.1, 219.5)), 80);
			far(c, "cl", glide(v.add(257, 3.8, 215), v.add(245, 3.3, 214), 84), still(v.add(246, 1.6, 201)), 80); far(c, "ck", glide(v.add(251, 20, 239), v.add(244, 19, 233), 84), still(v.add(232, 17, 219)), 80); }
		if (want("gu")) { Vec3 v = Vec3.atLowerCornerOf(m.get("guru_house")).add(8, 5, 9.5); to(c, s, namek, v.add(0, 30, 0), 10); far(c, "gu", orbit(v, 28, 11, 215, 0.7), still(v), 96); }
		if (want("fs")) { Vec3 v = Vec3.atLowerCornerOf(m.get("frieza_ship")).add(15, 7, 15); to(c, s, namek, v.add(0, 30, 0), 10); far(c, "fs", orbit(v, 35, 12, 215, 0.7), still(v), 96); }
		if (want("kk0") || want("kk1")) { to(c, s, other, new Vec3(107, 230, -3718), 10); Vec3 v = new Vec3(107, 165, -3718); far(c, "kk0", orbit(v, 125, 48, 200, 0.6), still(v), 96); far(c, "kk1", glide(new Vec3(124, 211, -3699), new Vec3(96, 208, -3705), 90), still(new Vec3(106, 207, -3722)), 90); }
		if (want("ci")) { Vec3 v = new Vec3(72, 106, 50); to(c, s, other, v.add(0, 30, 0), 11); far(c, "ci", orbit(v, 105, 42, 30, 0.6), still(v), 96); }
	}
	/** Like go, in any world. */
	static void to(ClientGameTestContext c, TestServerContext s, String world, Vec3 v, int r) { s.runCommand("execute in " + world + " run tp @p " + v.x + " " + v.y + " " + v.z); c.waitTicks(60); go(c, s, v, r); }
	private static void places(ClientGameTestContext c, TestServerContext s, java.util.Map<String, BlockPos> m) {
		s.runCommand("gamemode spectator @p"); hud(c, false);
		round(c, s, "minecraft:overworld", "goku_house", Vec3.atLowerCornerOf(m.get("goku_house")).add(18, 6, 18), 34, 13, 200, 0.45);
		round(c, s, "minecraft:overworld", "kame_house", Vec3.atLowerCornerOf(m.get("kame_house")).add(29, 14, 29), 40, 14, 210, 0.45);
		round(c, s, "dbcport:namek", "guru_house", Vec3.atLowerCornerOf(m.get("guru_house")).add(12, 7, 12), 32, 12, 215, 0.45);
		round(c, s, "dbcport:namek", "frieza_ship", Vec3.atLowerCornerOf(m.get("frieza_ship")).add(15, 7, 15), 36, 12, 215, 0.45);
		round(c, s, "minecraft:overworld", "lookout", new Vec3(69, 214, 40), 85, 26, 210, 0.4);
		round(c, s, "dbcport:other_world", "king_kai", new Vec3(107, 165, -3718), 125, 48, 200, 0.4);
		s.runCommand("execute in dbcport:other_world run tp @p 107.5 206 -3714.5 180 0"); c.waitTicks(60); if (want("king_kai2")) { var pos = glide(new Vec3(122, 210, -3700), new Vec3(98, 208, -3706), len(80, 110)); settle(c, pos, still(new Vec3(106, 207, -3722)), 20); shoot(c, "king_kai2", 0, len(80, 110), pos, still(new Vec3(106, 207, -3722))); }
	}
	private static void round(ClientGameTestContext c, TestServerContext s, String world, String name, Vec3 mid, double r, double up, double from, double turn) {
		if (!want(name)) return; view(c, CameraType.FIRST_PERSON);
		var pos = orbit(mid, r * far(1, 1.45), up * far(1, 1.3), from, turn); Vec3 a = pos.apply(35); s.runCommand("execute in " + world + " run tp @p " + a.x + " " + a.y + " " + a.z); c.waitTicks(100); settle(c, pos, still(mid), 60); shoot(c, name, 0, len(70, name.equals("king_kai") ? 100 : 66), pos, still(mid)); view(c, CameraType.FIRST_PERSON); c.waitTicks(3);
	}
}
