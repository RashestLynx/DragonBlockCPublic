package dbcport;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Whis's training. Not in the original, which sells God Form for training points: the tasks follow what Dragon Ball Super shows of
 * Whis's lessons (a good meal, chores, weights, the vanishing road, moving without thinking, keeping ki inside).
 */
public final class Training {
	private Training() {}
	private static final class Run { net.minecraft.core.BlockPos at; float pay = 9; Display.ItemDisplay drone; Vec3 last; double walked; int still, clock, calm, tried = -99; boolean swung; KiProjectile ball; }
	private static final Map<UUID, Run> RUNS = new HashMap<>();
	private static final net.minecraft.resources.Identifier WEIGHT = DbcPort.id("training_weights");

	/** Lessons on Beerus's planet, as often as one likes and outside the story: kind, how much of it, and its share of the reward. */
	public record Lesson(String kind, String name, int need, double share) {}
	public static final Lesson[] LESSONS = {new Lesson("spar", "Touch Whis", 10, 1), new Lesson("spar2", "Touch Whis: faster", 10, 1.6), new Lesson("road", "Run around the planet", 500, 1.6), new Lesson("weights", "Walk in heavy clothes", 120, 0.8), new Lesson("calm", "Hold your ki still", 20, 0.8), new Lesson("chores", "Trim the hedges", 20, 0.6),
		new Lesson("lap", "Lap with heavy hands", 500, 2.2), new Lesson("sheets", "Change Beerus's sheets", 12, 1.4), new Lesson("deflect", "Punch back the ki", 12, 1.4)};
	/** Exercises at a running gravity machine, after Vegeta's gravity room: not in the original. */
	public static final Lesson[] ROOM = {new Lesson("g_punch", "Punches", 60, 1), new Lesson("g_laps", "Laps", 120, 1.2), new Lesson("g_drones", "Training drone", 12, 1.6)};
	private static Lesson pick(int i) { return i < LESSONS.length ? LESSONS[i] : ROOM[i - LESSONS.length]; }
	private static boolean room(Lesson t) { return t != null && t.kind.startsWith("g_"); }
	private static final Map<UUID, int[]> FREE = new HashMap<>();
	private static Lesson free(ServerPlayer p) { int[] f = FREE.get(p.getUUID()); return f == null ? null : pick(f[0]); }
	/** What a lesson pays: more for the stronger, more under weights. */
	static int reward(ServerPlayer p, Lesson t) { PlayerData d = DbcPort.get(p); Run r = RUNS.get(p.getUUID()); return reward(d, t, room(t) && r != null && r.pay < 9 ? r.pay : Gear.bonus(p, d)); }
	public static int reward(PlayerData d, Lesson t, float bonus) { return (int) ((300 + 15.0 * Forms.level(d.attrs)) * t.share * bonus); }
	/** Starts an exercise at a gravity machine; a number outside the list ends it. */
	static void room(ServerPlayer p, int n, net.minecraft.core.BlockPos at) {
		if (n < 0 || n >= ROOM.length) { if (room(free(p))) { stop(p); p.sendOverlayMessage(Component.translatable("dbcport.room_end")); } return; } if (!DbcPort.get(p).created()) return;
		stop(p); FREE.put(p.getUUID(), new int[] {LESSONS.length + n, 0}); Run r = new Run(); r.at = at; RUNS.put(p.getUUID(), r); p.sendSystemMessage(Component.translatable("dbcport.lesson_" + ROOM[n].kind)); DbcPort.sound(p, "powerup", 0.4F);
	}
	/** The drone circles beside the machine; it changes sides after every third ball sent back. */
	private static Vec3 post(ServerPlayer p, Run r, int done) {
		Vec3 c = Vec3.atCenterOf(r.at); double a = Math.atan2(p.getZ() - c.z, p.getX() - c.x) + (done / 3 % 2 == 0 ? 1 : -1) * (1.6 + 0.3 * Math.sin(r.clock / 23.0)), y = c.y + 1.7 + 0.25 * Math.sin(r.clock / 9.0);
		for (double k = 4; k > 1; k -= 0.5) { Vec3 v = new Vec3(c.x + Math.cos(a) * k, y, c.z + Math.sin(a) * k); if (p.level().getBlockState(net.minecraft.core.BlockPos.containing(v)).isAir()) return v; } return new Vec3(c.x, y + 0.6, c.z);
	}
	private static Display.ItemDisplay drone(ServerPlayer p, Vec3 v) {
		Display.ItemDisplay e = new Display.ItemDisplay(net.minecraft.world.entity.EntityTypes.ITEM_DISPLAY, p.level()); net.minecraft.nbt.CompoundTag t = new net.minecraft.nbt.CompoundTag(); t.putInt("teleport_duration", 2);
		e.load(net.minecraft.world.level.storage.TagValueInput.create(net.minecraft.util.ProblemReporter.DISCARDING, p.registryAccess(), t)); ItemStack s = new ItemStack(Items.IRON_BLOCK); s.set(DataComponents.ITEM_MODEL, DbcPort.id("training_drone")); e.getSlot(0).set(s);
		e.addTag(DRONE); e.setPos(v); p.level().addFreshEntity(e); return e;
	}
	private static final String DRONE = "dbcport.drone";
	/** Drones left behind by a crash. */
	static void sweep(ServerLevel l, net.minecraft.core.BlockPos at) { for (Display.ItemDisplay e : l.getEntitiesOfClass(Display.ItemDisplay.class, new net.minecraft.world.phys.AABB(at).inflate(12), e -> e.entityTags().contains(DRONE))) if (RUNS.values().stream().noneMatch(r -> r.drone == e)) e.discard(); }
	/** While Whis fights he is not also standing at his place. */
	static boolean sparring(ServerLevel l) { return l.players().stream().anyMatch(p -> { Lesson t = free(p); return t != null && (t.kind.startsWith("spar") || t.kind.equals("deflect")); }); }
	/** While he sleeps upstairs he is not also standing outside. */
	static boolean asleep(ServerLevel l) { return l.players().stream().anyMatch(p -> { Lesson t = free(p); return t != null && t.kind.equals("sheets"); }); }
	private static void send(ServerLevel l, ServerPlayer p, String who) { for (Fighter f : l.getEntitiesOfClass(Fighter.class, p.getBoundingBox().inflate(48), f -> f.mode() == Fighter.RESIDENT && f.kind().equals(who))) f.vanish(); }
	private static void hand(ServerPlayer p, String item, int n) { if (!p.getInventory().contains(s -> s.is(Gear.ALL.get(item)))) Gear.give(p, new ItemStack(Gear.ALL.get(item), n)); }
	static void lesson(ServerPlayer p, int n) {
		if (p.level().dimension() != Worlds.BEERUS) return; stop(p); FREE.put(p.getUUID(), new int[] {n, 0}); RUNS.put(p.getUUID(), new Run()); Lesson t = LESSONS[n]; ServerLevel l = p.level();
		if (t.kind.startsWith("spar")) { send(l, p, "whismaster"); Fighter.spawn(p, "Whis", Story.place(p, 4, 0)).setup(Fighter.SPAR, -1, 1, 0, null); }
		switch (t.kind) {
			case "lap" -> hand(p, "training_grips", 1);
			case "chores" -> hand(p, "garden_shears", 1);
			case "deflect" -> { send(l, p, "whismaster"); Fighter.spawn(p, "Whis", Story.place(p, 11, 0)).setup(Fighter.FRIEND, -1, 1, 0, null); }
			case "sheets" -> { hand(p, "clean_sheets", 1); hand(p, "dried_sardine", 3); send(l, p, "Beerus"); if (!asleep(l, p)) bed(l, 12); p.teleportTo(l, 0.5, BED, -46.5, java.util.Set.of(), 180F, 20F, true); Fighter f = Fighter.spawn(p, "Beerus", new Vec3(0.5, BED + 1, -53.5)); f.setup(Fighter.FRIEND, -1, 1, 0, null); f.sleep(); }
			default -> { }
		}
		if (t.kind.equals("chores")) for (int i = 0, k = 0; i < 400 && k < 26; i++) { net.minecraft.core.BlockPos b = new net.minecraft.core.BlockPos(p.getBlockX() + p.getRandom().nextInt(41) - 20, 131, p.getBlockZ() + p.getRandom().nextInt(41) - 20); if (l.getBlockState(b).isAir() && l.getBlockState(b.below()).is(net.minecraft.world.level.block.Blocks.WARPED_NYLIUM)) { l.setBlockAndUpdate(b, net.minecraft.world.level.block.Blocks.AZALEA_LEAVES.defaultBlockState().setValue(net.minecraft.world.level.block.LeavesBlock.PERSISTENT, true)); k++; } }
		Story.line(p, "dbcport.lesson_" + t.kind);
	}
	/** How far the lesson of one's own choice is; -1 without one. */
	public static int progress(ServerPlayer p) { int[] f = FREE.get(p.getUUID()); return f == null ? -1 : f[1]; }
	private static int done(ServerPlayer p) { int[] f = FREE.get(p.getUUID()); return f != null ? f[1] : Story.get(p).count(Story.open(p, "train")); }
	private static int need(ServerPlayer p) { Lesson t = free(p); return t != null ? t.need : Story.get(p).mission().steps().get(Story.open(p, "train")).need(); }

	static String kind(ServerPlayer p) { Lesson t = free(p); if (t != null) return t.kind; int i = Story.open(p, "train"); return i < 0 ? "" : Story.get(p).mission().steps().get(i).kind(); }
	private static void add(ServerPlayer p, int n) {
		int[] f = FREE.get(p.getUUID()); if (f == null) { story(p, n); return; }
		Lesson t = pick(f[0]); f[1] = Math.max(0, f[1] + n); if (f[1] < t.need) { if (!t.kind.equals("road") && !t.kind.equals("weights") && !t.kind.equals("lap") && !t.kind.equals("g_laps") || f[1] % 10 == 0) p.sendOverlayMessage(Component.translatable("dbcport.lesson", t.name, f[1], t.need)); return; }
		int won = reward(p, t); if (room(t)) Town.round(p); stop(p); PlayerData d = DbcPort.get(p).copy(); d.tp = (int) Math.min(Formulas.MAX_TP, (long) d.tp + won); DbcPort.set(p, d); DbcPort.sound(p, "powerup", 0.6F); p.sendSystemMessage(Component.translatable(room(t) ? "dbcport.room_done" : "dbcport.lesson_done", won));
	}
	private static void story(ServerPlayer p, int n) { Story.count(p, Story.open(p, "train"), n); }
	static void start(ServerPlayer p, Story.Mission m) {
		String k = kind(p); if (k.isEmpty()) return;
		RUNS.put(p.getUUID(), new Run());
		if (!k.equals("survive")) Story.call(p);
		if (k.startsWith("spar")) { Fighter w = Fighter.friend(p, "Whis"); if (w != null) w.setup(Fighter.SPAR, -1, 1, 0, null); }
		if (k.equals("survive") && Fighter.mine(p, 0).isEmpty()) {
			Fighter f = Fighter.spawn(p, "Beerus", Story.place(p, 6, 0)); f.setup(Fighter.ENEMY, 0, 75000, Math.max(1, DbcPort.get(p).maxBody() / 14), null);
		}
	}
	/** Beerus's bed on the first floor of the palace: seven rows of blankets, white pillows behind them. */
	private static final int BED = 149;
	private static final BlockState FRESH = net.minecraft.world.level.block.Blocks.WOOL.purple().defaultBlockState(), WORN = net.minecraft.world.level.block.Blocks.WOOL.brown().defaultBlockState();
	private static java.util.List<net.minecraft.core.BlockPos> blankets(ServerLevel l, BlockState is) { java.util.List<net.minecraft.core.BlockPos> a = new java.util.ArrayList<>(); for (int x = -4; x <= 4; x++) for (int z = -56; z <= -50; z++) { var b = new net.minecraft.core.BlockPos(x, BED, z); if (l.getBlockState(b) == is) a.add(b); } return a; }
	/** Makes the bed fresh, then wears out so many blankets. */
	private static void bed(ServerLevel l, int worn) { for (var b : blankets(l, WORN)) l.setBlockAndUpdate(b, FRESH); var a = blankets(l, FRESH); java.util.Collections.shuffle(a); for (int i = 0; i < Math.min(worn, a.size()); i++) l.setBlockAndUpdate(a.get(i), WORN); }
	private static boolean asleep(ServerLevel l, ServerPlayer but) { return l.players().stream().anyMatch(q -> { Lesson t = q == but ? null : free(q); return t != null && t.kind.equals("sheets"); }); }
	/** Fresh sheets on one worn blanket. */
	static boolean sheet(ServerPlayer p, net.minecraft.core.BlockPos b) {
		if (!kind(p).equals("sheets") || p.level().getBlockState(b) != WORN) return false; p.level().setBlockAndUpdate(b, FRESH); p.level().playSound(null, b, net.minecraft.sounds.SoundEvents.ARMOR_EQUIP_LEATHER.value(), net.minecraft.sounds.SoundSource.PLAYERS, 1F, 1.2F); add(p, 1); return true;
	}
	/** The smell of a dried sardine keeps him quiet for ten seconds. */
	static boolean sardine(ServerPlayer p) {
		Run r = RUNS.get(p.getUUID()); Fighter f = r != null && kind(p).equals("sheets") ? Fighter.sleeper(p) : null; if (f == null || f.distanceTo(p) > 9) { p.sendOverlayMessage(Component.translatable("dbcport.sheets_none")); return false; }
		r.calm = 200; p.sendOverlayMessage(Component.translatable("dbcport.sheets_calm")); p.level().sendParticles(net.minecraft.core.particles.ParticleTypes.HEART, f.getX(), f.getY() + 1, f.getZ(), 5, 0.6, 0.3, 0.6, 0); return true;
	}
	/** A ball of the deflecting lesson reached the player. */
	static void missed(ServerPlayer p) { hurt(p, 20); DbcPort.sound(p, "blast", 0.6F); if (kind(p).equals("deflect") || kind(p).equals("g_drones")) { p.sendOverlayMessage(Component.translatable("dbcport.deflect_miss")); if (done(p) > 0) add(p, -1); } }
	/** A lesson hurts, but it does not kill. */
	private static void hurt(ServerPlayer p, int part) { PlayerData d = DbcPort.get(p).copy(); d.body = Math.max(Math.max(1, d.maxBody() / 10), d.body - d.maxBody() / part); if (!p.isCreative() && d.body < DbcPort.get(p).body) DbcPort.set(p, d); }
	static boolean grips(net.minecraft.world.entity.player.Player p) { Item g = Gear.ALL.get("training_grips"); return p.getMainHandItem().is(g) || p.getOffhandItem().is(g); }
	static void stop(ServerPlayer p) {
		Run old = RUNS.remove(p.getUUID()); weight(p, 0); if (old != null && old.ball != null) old.ball.discard(); if (old != null && old.drone != null) old.drone.discard(); if (room(free(p))) { FREE.remove(p.getUUID()); return; }
		if (kind(p).equals("sheets") && free(p) != null) { Fighter f = Fighter.sleeper(p); if (f != null) f.vanish(); ServerLevel b = p.level().getServer().getLevel(Worlds.BEERUS); if (b != null && !asleep(b, p)) bed(b, 0); if (p.level() == b && p.isAlive() && p.getY() > BED - 2 && p.getY() < BED + 14) p.teleportTo(b, 0.5, 131, 26.5, java.util.Set.of(), 180F, 0F, true); }
		Fighter w = Fighter.friend(p, "Whis"); if (FREE.remove(p.getUUID()) != null && w != null) w.vanish(); else if (w != null) w.setup(Fighter.FRIEND, -1, 1, 0, null);
		for (Fighter f : Fighter.mine(p, 0)) if (f.kind().equals("Beerus") && f.untouchable()) f.vanish();
	}
	private static void weight(ServerPlayer p, double v) {
		AttributeInstance a = p.getAttribute(Attributes.MOVEMENT_SPEED); if (a == null) return;
		AttributeModifier now = a.getModifier(WEIGHT);
		if (v == 0) { if (now != null) a.removeModifier(WEIGHT); }
		else if (now == null || now.amount() != v) a.addOrUpdateTransientModifier(new AttributeModifier(WEIGHT, v, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
	}

	static void tick(ServerPlayer p) {
		if (free(p) != null) {
			if (room(free(p))) { Run r = RUNS.get(p.getUUID()); if (r == null || !p.isAlive() || p.position().distanceTo(Vec3.atCenterOf(r.at)) > GearBlocks.REACH + 4 || !(p.level().getBlockEntity(r.at) instanceof GearBlocks.Machine)) { stop(p); p.sendOverlayMessage(Component.translatable("dbcport.room_end")); } }
			else if (p.level().dimension() != Worlds.BEERUS || !p.isAlive()) stop(p);
		}
		String k = kind(p); if (k.isEmpty()) { weight(p, 0); return; }
		Run r = RUNS.get(p.getUUID());
		// After a reload the mission is still running but nothing stands ready: Start brings it back
		if (r == null) return;
		r.clock++; Vec3 now = p.position(); double moved = r.last == null ? 0 : Math.min(1.5, now.subtract(r.last).horizontalDistance()); r.last = now;
		int done = done(p), need = need(p);
		if (k.startsWith("g_")) { weight(p, 0); gym(p, r, k, moved, done, need); return; }
		boolean half = done * 2 >= need;
		weight(p, k.equals("weights") ? half ? -0.6 : -0.4 : k.equals("base") ? -0.4 : k.equals("lap") ? -0.3 : 0);
		switch (k) {
			case "survive" -> { if (r.clock % 20 == 0) add(p, 1); }
			case "weights", "road", "lap" -> {
				boolean road = !k.equals("weights");
				if (Flight.mode(p) != 0) { if (r.clock % 40 == 0) p.sendOverlayMessage(Component.translatable("dbcport.road_fly")); return; }
				if (k.equals("lap") && !grips(p)) { if (r.clock % 20 == 0) p.sendOverlayMessage(Component.translatable("dbcport.lap_hold")); moved = 0; }
				r.walked += moved; r.still = moved < 0.1 ? r.still + 1 : 0;
				if (road && r.still == 40 && done > 0) { r.walked = 0; add(p, -done); p.sendOverlayMessage(Component.translatable("dbcport.road_reset")); return; }
				int whole = (int) r.walked; if (whole > 0) { r.walked -= whole; add(p, whole); }
				if (!road && !half && (done + whole) * 2 >= need) Story.line(p, "dbcport.weights");
			}
			case "calm" -> {
				PlayerData d = DbcPort.get(p);
				if (r.clock % 50 == 0) { PlayerData c = d.copy(); c.release = Math.clamp(d.release + (p.getRandom().nextBoolean() ? 10 : -10), 5, 50); DbcPort.set(p, c); p.sendOverlayMessage(Component.translatable("dbcport.calm_push")); }
				if (r.clock % 20 == 0) add(p, d.release >= 20 && d.release <= 30 ? 1 : -1);
			}
			case "sheets" -> {
				Fighter f = Fighter.sleeper(p); if (f == null) { if (r.clock > 100) stop(p); return; } if (r.calm > 0) { r.calm--; return; } int at = r.clock % 130;
				if (at == 100) { p.sendOverlayMessage(Component.translatable("dbcport.sheets_stir")); DbcPort.sound(p, "swoop", 0.8F); }
				if (at >= 100 && at % 3 == 0) p.level().sendParticles(new net.minecraft.core.particles.DustParticleOptions(0xAF37E4, 2F), f.getX(), f.getY() + 0.6, f.getZ(), 10, 1.6, 0.4, 1.6, 0);
				if (at != 125) return; DbcPort.sound(p, "boom", 0.6F); p.level().sendParticles(net.minecraft.core.particles.ParticleTypes.EXPLOSION, f.getX(), f.getY() + 0.8, f.getZ(), 6, 1.8, 0.4, 1.8, 0);
				Vec3 v = now.subtract(f.position()); if (v.horizontalDistance() > 4.6 || Math.abs(v.y) > 5) return;
				hurt(p, 12); Vec3 out = v.horizontal().lengthSqr() < 0.01 ? new Vec3(0, 0, 1) : v.horizontal().normalize(); p.push(out.x * 1.1, 0.45, out.z * 1.1); p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(p)); p.sendOverlayMessage(Component.translatable("dbcport.sheets_hit"));
				if (done > 0) { var a = blankets(p.level(), FRESH); if (!a.isEmpty()) { p.level().setBlockAndUpdate(a.get(p.getRandom().nextInt(a.size())), WORN); f(p, -1); } }
			}
			case "deflect" -> {
				Fighter w = Fighter.friend(p, "Whis"); if (w == null) { stop(p); return; }
				if (r.clock % 50 == 30 && w.distanceTo(p) < 30) {
					if (r.ball != null) r.ball.discard(); KiProjectile b = r.ball = new KiProjectile(DbcPort.KI, p.level()); b.configure(1, 0x9FD8FF, 0.45F, KiProjectile.BLAST); b.setDrill(); b.setOwner(w); b.setPos(w.getX(), w.getEyeY() - 0.3, w.getZ()); b.setOrigin(b.position());
					Vec3 v = p.getEyePosition().add(0, -0.3, 0).subtract(b.position()); b.shoot(v.x, v.y, v.z, done * 2 >= need ? 0.6F : 0.42F, 0F); p.level().addFreshEntity(b); w.swing(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT, true); DbcPort.sound(p, "blast", 0.6F);
				}
				// One clean punch at the right moment: whoever hammers away never gets a fresh one in
				boolean s = p.isSwinging(), fresh = s && !r.swung; r.swung = s; if (!fresh) return; boolean rested = r.clock - r.tried > 12; r.tried = r.clock; KiProjectile b = r.ball; if (!rested || b == null || b.isRemoved() || b.getOwner() == p) return;
				Vec3 v = b.position().subtract(p.getEyePosition()); if (v.length() > 4 || v.length() > 1 && v.normalize().dot(p.getLookAngle()) < 0.5) return;
				b.setOwner(p); Vec3 back = w.getEyePosition().subtract(b.position()); b.tickCount = 0; b.shoot(back.x, back.y, back.z, 1.2F, 0F); DbcPort.sound(p, "punch2", 0.8F); p.sendOverlayMessage(Component.translatable("dbcport.deflect_hit")); add(p, 1);
			}
			default -> { }
		}
	}
	/** One tick in the gravity room. The lightest pull of the whole exercise counts for the pay, so turning it up at the end gains nothing. */
	private static void gym(ServerPlayer p, Run r, String k, double moved, int done, int need) {
		if (p.getAttachedOrElse(Gear.PULL, 1F) <= 1F) { if (r.clock > 40 && r.clock % 20 == 0) p.sendOverlayMessage(Component.translatable("dbcport.room_off")); if (r.ball != null) { r.ball.discard(); r.ball = null; } return; }
		PlayerData d = DbcPort.get(p); float left = Worlds.burden(p, d, Formulas.STR); r.pay = Math.min(r.pay, Gear.bonus(p, d));
		if (r.clock % 20 == 0) { if (left < 0.25F) hurt(p, 40); p.level().sendParticles(new net.minecraft.core.particles.DustParticleOptions(0xFF5040, 1F), p.getX(), p.getY() + 0.2, p.getZ(), 6, 0.5, 0.1, 0.5, 0); }
		switch (k) {
			// Heavy arms: the more it pulls, the longer until the next punch counts
			case "g_punch" -> { if (p.isSwinging() && r.clock - r.tried >= 8 + (int) (8 * (1 - left))) { r.tried = r.clock; DbcPort.sound(p, "swoop", 0.3F); add(p, 1); } }
			case "g_laps" -> { if (Flight.mode(p) != 0) { if (r.clock % 40 == 0) p.sendOverlayMessage(Component.translatable("dbcport.room_fly")); return; } r.walked += moved; int whole = (int) r.walked; if (whole > 0) { r.walked -= whole; add(p, whole); } }
			case "g_drones" -> {
				Vec3 v = post(p, r, done); if (r.drone == null || r.drone.isRemoved()) r.drone = drone(p, v); Vec3 to = p.getEyePosition().add(0, -0.3, 0).subtract(v); r.drone.setPos(v); r.drone.setYRot((float) Math.toDegrees(Math.atan2(to.x, -to.z))); r.drone.setXRot((float) Math.toDegrees(Math.atan2(to.y, to.horizontalDistance()))); // items are shown from behind
				if (r.ball != null && r.ball.getOwner() == p && r.ball.position().distanceTo(v) < 1.3) { p.level().sendParticles(net.minecraft.core.particles.ParticleTypes.ELECTRIC_SPARK, v.x, v.y, v.z, 25, 0.3, 0.3, 0.3, 0.2); DbcPort.soundAt(p.level(), v, "boom", 0.4F); r.ball.discard(); r.ball = null; }
				if (r.clock % 50 == 30) {
					if (r.ball != null) r.ball.discard(); KiProjectile b = r.ball = new KiProjectile(DbcPort.KI, p.level()); b.configure(1, 0xFF6A3A, 0.4F, KiProjectile.BLAST); b.setDrill(); b.setOwner(r.drone); b.setPos(v); b.setOrigin(v); b.shoot(to.x, to.y, to.z, done * 2 >= need ? 0.55F : 0.38F, 0F); p.level().addFreshEntity(b); DbcPort.sound(p, "blast", 0.5F);
				}
				boolean s = p.isSwinging(), fresh = s && !r.swung; r.swung = s; if (!fresh) return; boolean rested = r.clock - r.tried > 12; r.tried = r.clock; KiProjectile b = r.ball; if (!rested || b == null || b.isRemoved() || b.getOwner() == p) return;
				Vec3 q = b.position().subtract(p.getEyePosition()); if (q.length() > 4 || q.length() > 1 && q.normalize().dot(p.getLookAngle()) < 0.5) return;
				b.setOwner(p); Vec3 back = v.subtract(b.position()); b.tickCount = 0; b.shoot(back.x, back.y, back.z, 1.2F, 0F); DbcPort.sound(p, "punch2", 0.8F); add(p, 1);
			}
			default -> { }
		}
	}
	private static void f(ServerPlayer p, int n) { int[] f = FREE.get(p.getUUID()); if (f != null) f[1] = Math.max(0, f[1] + n); }
	static void onBreak(ServerPlayer p, BlockState s, net.minecraft.core.BlockPos at) {
		if (kind(p).equals("chores") && (s.is(BlockTags.LEAVES) || s.is(BlockTags.FLOWERS) || s.is(BlockTags.REPLACEABLE_BY_TREES) || s.canBeReplaced())) add(p, 1);
		// Garden Shears take the hedges next to it along
		if (at != null && p.getMainHandItem().is(Gear.ALL.get("garden_shears"))) for (var b : net.minecraft.core.BlockPos.betweenClosed(at.offset(-1, 0, -1), at.offset(1, 0, 1))) if (kind(p).equals("chores") && p.level().getBlockState(b).is(net.minecraft.world.level.block.Blocks.AZALEA_LEAVES)) { p.level().destroyBlock(b.immutable(), false); add(p, 1); }
	}
	static void onHit(ServerPlayer p) {
		if (!kind(p).equals("base")) return;
		if (!Forms.changed(DbcPort.get(p)) && DbcPort.get(p).kaio == 0) add(p, 1); else p.sendOverlayMessage(Component.translatable("dbcport.base_only"));
	}
	/** The player reached Whis while he was glowing, or not. */
	static void spar(ServerPlayer p, Fighter whis, boolean open) {
		if (open) { whis.close(); DbcPort.sound(p, "punch1", 0.7F); p.sendOverlayMessage(Component.translatable("dbcport.spar_hit")); add(p, 1); }
		else { whis.dodge(p); p.sendOverlayMessage(Component.translatable(p.getRandom().nextBoolean() ? "dbcport.spar_think" : "dbcport.spar_tense")); }
	}
	static int window(ServerPlayer p) { return kind(p).equals("spar2") ? 14 : 24; }

	/** Talking to Whis or Beerus with food in hand. Returns true if the talk was about food. */
	static boolean food(ServerPlayer p, ItemStack held, boolean whis) {
		if (kind(p).equals("sheets") && !whis && held.is(Gear.ALL.get("dried_sardine"))) { if (sardine(p) && !p.isCreative()) held.shrink(1); return true; }
		String k = kind(p); boolean meal = whis && k.equals("meal"), sweet = !whis && k.equals("pudding");
		if (!meal && !sweet) return false;
		boolean ok = meal ? held.has(DataComponents.FOOD) && !raw(held) : sweet(held);
		Story.line(p, ok ? meal ? "dbcport.meal_ok" : "dbcport.pudding_ok" : meal ? "dbcport.meal_need" : "dbcport.pudding_need");
		if (ok) { if (!p.isCreative()) held.shrink(1); DbcPort.sound(p, "senzu", 0.5F); add(p, 1); }
		return true;
	}
	private static boolean raw(ItemStack s) { return s.is(Items.BEEF) || s.is(Items.PORKCHOP) || s.is(Items.CHICKEN) || s.is(Items.MUTTON) || s.is(Items.RABBIT) || s.is(Items.COD) || s.is(Items.SALMON) || s.is(Items.POTATO) || s.is(Items.ROTTEN_FLESH) || s.is(Items.SPIDER_EYE) || s.is(Items.POISONOUS_POTATO) || s.is(Items.PUFFERFISH); }
	private static boolean sweet(ItemStack s) { return s.is(Items.CAKE) || s.is(Items.COOKIE) || s.is(Items.PUMPKIN_PIE) || s.is(Items.HONEY_BOTTLE) || s.is(Items.SWEET_BERRIES) || s.is(Items.GLOW_BERRIES) || s.is(Items.SUGAR); }
}
