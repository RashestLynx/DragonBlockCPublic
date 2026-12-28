package dbcport;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.io.DataInputStream;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;
import java.util.zip.GZIPInputStream;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Interval;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.biome.NoiseBiomeResolver;
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunction;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.DfRewriteRule;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;

/**
 * The land of the world type "Dragon Block C" (user's request, not in the original): one great island drawn by tools/make_world.py, the same in every world. The drawing gives
 * the height and the kind of land; Minecraft's own rules make caves, ores, trees and villages from them. Outside the drawing Minecraft's own land goes on.
 */
public final class WorldMap {
	private WorldMap() {}
	/** Caves, trees and everything else that Minecraft rolls dice for. Picked so that the drawing lies in open sea and no village stands in a building's way (tools/make_world.py). */
	public static final String SEED = "3083510";
	/** The places are where the Bedrock version has them. y is the lowest block, as in Places. */
	static final Map<String, BlockPos> SITES = Map.of("goku_house", new BlockPos(-3928, 68, 2480), "cell_arena", new BlockPos(6088, 68, 6088), "babidi_ship", new BlockPos(8456, 74 - 61, -5112), "kame_house", new BlockPos(-8288, 59, -5892), "west_city", new BlockPos(-15831, 68, -4331));
	static final BlockPos START = new BlockPos(42, 67, 190);
	private static int n, step, from; private static short[] height; private static byte[] kind, wild, full;

	static void init() {
		try (var in = new DataInputStream(new GZIPInputStream(WorldMap.class.getResourceAsStream("/dbcport/world/map.gz")))) {
			n = in.readShort(); step = in.readShort(); from = in.readShort(); int kinds = in.readShort(); for (int i = 0; i < kinds; i++) in.skipNBytes(in.readShort());
			height = new short[n * n]; for (int i = 0; i < n * n; i++) height[i] = in.readShort(); kind = in.readNBytes(n * n); wild = in.readNBytes(n * n); full = in.readNBytes(n * n);
		} catch (Exception e) { throw new IllegalStateException("dbcport: cannot read the world map", e); }
		Registry.register(BuiltInRegistries.DENSITY_FUNCTION_TYPE, DbcPort.id("map"), Drawn.CODEC); Registry.register(BuiltInRegistries.BIOME_SOURCE, DbcPort.id("map"), Land.CODEC);
	}
	/** Whether this world has the drawn land. */
	public static boolean is(ServerLevel l) { return l.getChunkSource().getGenerator().getBiomeSource() instanceof Land; }

	private static float at(byte[] a, short[] b, int i) { return b != null ? b[i] / 64F : (a[i] & 255) / 255F; }
	private static float read(byte[] a, short[] b, int x, int z) {
		float fx = Math.clamp((x - from) / (float) step, 0F, n - 1.001F), fz = Math.clamp((z - from) / (float) step, 0F, n - 1.001F); int ix = (int) fx, iz = (int) fz, i = iz * n + ix; fx -= ix; fz -= iz;
		return (at(a, b, i) * (1 - fx) + at(a, b, i + 1) * fx) * (1 - fz) + (at(a, b, i + n) * (1 - fx) + at(a, b, i + n + 1) * fx) * fz;
	}
	private static float dot(int x, int z, int salt) { int h = x * 374761393 + z * 668265263 + salt; h = (h ^ h >>> 13) * 1274126177; return ((h ^ h >>> 16) & 0xFFFF) / 32767.5F - 1F; }
	/** Smooth and random, -1 to 1, about one wave in 40 blocks. */
	private static float bend(int x, int z, int salt) {
		int ix = Math.floorDiv(x, 20), iz = Math.floorDiv(z, 20); float u = (x - ix * 20) / 20F, v = (z - iz * 20) / 20F; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
		return (dot(ix, iz, salt) * (1 - u) + dot(ix + 1, iz, salt) * u) * (1 - v) + (dot(ix, iz + 1, salt) * (1 - u) + dot(ix + 1, iz + 1, salt) * u) * v;
	}
	/** How much the drawing counts here, 0 to 1. */
	private static float share(int x, int z) { int end = from + (n - 1) * step; return x <= from || z <= from || x >= end || z >= end ? 0F : read(full, null, x, z); }

	/** For WorldMaker: a square of 15 x 15 chunks, numbered from its middle, with nothing but deep sea. The same rule as in tools/ToBedrock.java. */
	static boolean open(int sx, int sz) {
		int a = sx * 240 - 160, b = sz * 240 - 160;
		for (int x = a; x <= a + 336; x += 8) for (int z = b; z <= b + 336; z += 8) { int ix = Math.round((x - from) / (float) step), iz = Math.round((z - from) / (float) step); if (ix < 0 || iz < 0 || ix >= n || iz >= n) return false; int i = iz * n + ix; if ((full[i] & 255) != 255 || height[i] > 44 * 64) return false; }
		return true;
	}
	/** One of the three numbers that shape Minecraft's land, taken from the drawing: how high, how firmly it keeps to that, how jagged. */
	record Drawn(String what, DensityFunction outside) implements DensityFunction {
		static final MapCodec<Drawn> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(Codec.STRING.fieldOf("what").forGetter(Drawn::what), DensityFunction.CODEC.fieldOf("outside").forGetter(Drawn::outside)).apply(i, Drawn::new));
		float value(int x, int z) { return switch (what) { case "offset" -> (read(null, height, x, z) - 128F) / 128F; case "factor" -> 6.3F - 1.8F * read(wild, null, x, z); default -> 0.22F * Math.max(0F, read(wild, null, x, z) - 0.4F); }; }
		@Override public DensitySampler compileSampler(DensityFunction.CompileContext c) {
			DensitySampler o = outside.compileSampler(c);
			return new DensitySampler() {
				@Override public float sampleValue(SamplerContext s, int x, int y, int z) { float w = share(x, z); return w <= 0F ? o.sampleValue(s, x, y, z) : w >= 1F ? value(x, z) : value(x, z) * w + o.sampleValue(s, x, y, z) * (1 - w); }
				@Override public void sampleVolume(SamplerContext s, DensityBuffer b, DensityVolume v) {
					o.sampleVolume(s, b, v); int i = 0;
					for (int a = 0; a < v.sizeX(); a++) for (int k = 0; k < v.sizeZ(); k++) { int x = v.blockX(a), z = v.blockZ(k); float w = share(x, z), d = w <= 0F ? 0F : value(x, z); for (int y = 0; y < v.sizeY(); y++, i++) if (w > 0F) b.set(i, d * w + b.get(i) * (1 - w)); }
				}
			};
		}
		@Override public DensityFunction rewriteChildren(DfRewriteRule r) { DensityFunction o = r.rewrite(outside); return o == outside ? this : new Drawn(what, o); }
		@Override public Interval range() { Interval o = outside.range(), d = switch (what) { case "offset" -> Interval.of(-1F, 1F); case "factor" -> Interval.of(4.5F, 6.3F); default -> Interval.of(0F, 0.14F); }; return Interval.encapsulating(o, d); }
		@Override public int domainAxes() { return outside.domainAxes() | DensityFunction.AXIS_X | DensityFunction.AXIS_Z; }
		@Override public MapCodec<? extends DensityFunction> codec() { return CODEC; }
	}
	/** The kind of land from the drawing. Deep below, Minecraft's own cave lands stay. */
	static final class Land extends BiomeSource {
		static final MapCodec<Land> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(Biome.CODEC.listOf().fieldOf("lands").forGetter(l -> l.lands), BiomeSource.CODEC.fieldOf("outside").forGetter(l -> l.outside)).apply(i, Land::new));
		private final List<Holder<Biome>> lands; private final BiomeSource outside;
		Land(List<Holder<Biome>> lands, BiomeSource outside) { this.lands = lands; this.outside = outside; }
		@Override protected MapCodec<? extends BiomeSource> codec() { return CODEC; }
		@Override protected Stream<Holder<Biome>> collectPossibleBiomes() { return Stream.concat(lands.stream(), outside.possibleBiomes().stream()); }
		@Override public NoiseBiomeResolver createResolver(Climate.Sampler s) {
			NoiseBiomeResolver o = outside.createResolver(s);
			return (qx, qy, qz) -> {
				int x = qx << 2, z = qz << 2, y = qy << 2; if (share(x, z) < 0.5F) return o.getNoiseBiome(qx, qy, qz);
				if (y < read(null, height, x, z) - 24) { Holder<Biome> deep = o.getNoiseBiome(qx, qy, qz); if (deep.is(Biomes.DRIPSTONE_CAVES) || deep.is(Biomes.LUSH_CAVES) || deep.is(Biomes.DEEP_DARK)) return deep; }
				// The drawing has one point for 20 blocks: the borders are bent a little, so that they do not run in steps
				float fx = (x - from + 9F * bend(x, z, 7919)) / step, fz = (z - from + 9F * bend(x, z, 104729)) / step;
				return lands.get(kind[Math.clamp(Math.round(fz), 0, n - 1) * n + Math.clamp(Math.round(fx), 0, n - 1)]);
			};
		}
	}
}
