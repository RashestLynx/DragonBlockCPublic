package dbcport;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Ki attacks tear up the ground, the stronger the wider (the original: ExplosionJRMC, by the size of the shot; by its damage here, at my wish).
 * The Bedrock version has the same numbers in rules.js (crater).
 */
public final class Crater {
	private Crater() {}
	public static final double MOST = 45;
	/** Holes up to this size open at once, wider ones from the middle outward over a few ticks. */
	private static final double AT_ONCE = 9; private static final int A_TICK = 9000;
	private static final java.util.ArrayDeque<Runnable> OPENING = new java.util.ArrayDeque<>(); private static int left;
	public static void register() {
		net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents.END_SERVER_TICK.register(s -> { left = A_TICK; for (int i = OPENING.size(); i > 0 && left > 0; i--) OPENING.poll().run(); });
		net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STOPPED.register(s -> OPENING.clear());
	}
	/** How much bigger everything gets in this form (my wish): 1 in the base form, about 1.25 as Super Saiyan, 1.8 as Blue. Not taken from the damage, because that stops growing at the highest attributes. */
	public static double might(PlayerData d) { PlayerData x = d.copy(); x.fuse = 0; java.util.Arrays.fill(x.attrs, 1000); return Math.clamp(1 + 0.3 * (x.formAttr(Formulas.WIL) / 1000.0 - 1), 1, 2.4); }
	/** By the attack's type, as Tech numbers them: wave, blast, disk, laser, spiral, big, barrage, shield, explosion. */
	private static final double[] WIDE = {1.1, 0.45, 0, 0.35, 0.65, 1.6, 0.3, 0, 1.15};

	/** How far the hole reaches from its middle. Below 0.8 there is none. */
	public static double radius(int type, boolean bursts, double damage) { return radius(type, bursts, false, damage, 1, 1); }
	/** charge: 1 fully charged, up to 2 when it is held on. spirit: the Spirit Bombs, the widest of all. */
	public static double radius(int type, boolean bursts, boolean spirit, double damage, double might, double charge) {
		double w = spirit ? 2 : type == Tech.BLAST && bursts ? 0.9 : WIDE[type], held = charge <= 1 ? 0.55 + 0.45 * charge : 1 + 0.3 * (charge - 1);
		double r = Math.min(MOST * Math.min(1, w / 2), w * (0.8 + 0.95 * Math.pow(Math.log10(1 + Math.max(0, damage)), 1.6)) * might * held); return r < 0.8 ? 0 : r;
	}
	/** Story worlds, the mod's buildings and everything round them stay as they are. */
	private static boolean open(ServerLevel l) { var d = l.dimension(); return d == Level.OVERWORLD || d == Level.NETHER || d == Level.END || d == Worlds.NAMEK || d == Worlds.VEGETA; }
	/** Water, chests and other blocks with something in them, Dragon Balls, and what no explosion breaks. */
	private static boolean breaks(BlockState b) {
		return !b.isAir() && !(b.getBlock() instanceof LiquidBlock) && b.getFluidState().isEmpty() && !b.hasBlockEntity() && !(b.getBlock() instanceof DragonBalls.Ball) && b.getBlock().getExplosionResistance() < 1200 && b.getBlock().defaultDestroyTime() >= 0;
	}
	/** Wide holes are bowls: not as deep as they are wide. */
	private static double deep(double r) { return r <= 10 ? 1 : 0.55 + 4.5 / r; }
	/** Digs the hole and says how many blocks went at once. */
	public static int dig(ServerLevel l, Vec3 at, double r, Entity by) {
		if (r <= 0 || !Config.get().worldDamage || !(by instanceof ServerPlayer) && !Config.get().enemyWorldDamage || !open(l)) return 0;
		if (r > AT_ONCE) { l.sendParticles(net.minecraft.core.particles.ParticleTypes.EXPLOSION_EMITTER, at.x, at.y + 1, at.z, (int) (r / 3), r * 0.35, r * 0.12, r * 0.35, 0); DbcPort.soundAt(l, at, "boom", 3F); }
		int k = (int) Math.ceil(r); BlockPos c = BlockPos.containing(at); java.util.List<int[]> columns = new java.util.ArrayList<>();
		for (int x = -k; x <= k; x++) for (int z = -k; z <= k; z++) if (x * x + z * z <= (k + 1) * (k + 1)) columns.add(new int[] {x, z});
		if (r > AT_ONCE) { columns.sort(java.util.Comparator.comparingInt(q -> q[0] * q[0] + q[1] * q[1])); open(l, at, r, by, c, columns, 0); return 0; }
		int n = 0; for (int[] q : columns) n += column(l, at, r, by, c.getX() + q[0], c.getZ() + q[1]); dust(l, at, r); return n;
	}
	private static void open(ServerLevel l, Vec3 at, double r, Entity by, BlockPos c, java.util.List<int[]> columns, int from) {
		int i = from; while (i < columns.size() && left > 0) { int[] q = columns.get(i++); left -= 4 + column(l, at, r, by, c.getX() + q[0], c.getZ() + q[1]); }
		if (i == columns.size()) { dust(l, at, r); return; } int next = i; OPENING.add(() -> open(l, at, r, by, c, columns, next));
	}
	private static void dust(ServerLevel l, Vec3 at, double r) { l.sendParticles(new net.minecraft.core.particles.BlockParticleOption(net.minecraft.core.particles.ParticleTypes.BLOCK, Blocks.DIRT.defaultBlockState()), at.x, at.y + 0.5, at.z, (int) Math.min(400, 20 * r), r * 0.4, r * 0.3, r * 0.4, 0.2); }
	private static int column(ServerLevel l, Vec3 at, double r, Entity by, int x, int z) {
		double rough = r - Math.min(0.12 * r, 1.2) * l.getRandom().nextDouble(), dx = x + 0.5 - at.x, dz = z + 0.5 - at.z, side = dx * dx + dz * dz, deep = deep(r); if (side > rough * rough) return 0;
		var chunk = l.getChunkSource().getChunkNow(x >> 4, z >> 4); if (chunk == null || Buildings.taken(l, chunk)) return 0; int n = 0; double high = Math.sqrt(rough * rough - side); BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();
		for (int y = Math.min((int) Math.floor(at.y + high), l.getMaxY()); y >= Math.max((int) Math.floor(at.y - high * deep), l.getMinY()); y--) {
			double dy = y + 0.5 - at.y; if (dy < 0) dy /= deep; double d = Math.sqrt(side + dy * dy); if (d > rough) continue; q.set(x, y, z); BlockState b = chunk.getBlockState(q); if (!breaks(b) || by instanceof ServerPlayer s && !l.mayInteract(s, q)) continue;
			// Only the rim tells its neighbours, so a big hole costs little; there sand falls and water runs in
			l.setBlock(q, Blocks.AIR.defaultBlockState(), d > rough - 1.6 ? Block.UPDATE_ALL | Block.UPDATE_SUPPRESS_DROPS : Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS); n++;
		}
		return n;
	}
}
