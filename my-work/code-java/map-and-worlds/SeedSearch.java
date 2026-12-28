package dbcport;

import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.Noises;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.XoroshiroRandomSource;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;

/** Only for making the world (tools): looks for a seed whose own land is sea all around the edge of the drawing. Never runs in a normal game. */
final class SeedSearch {
	private SeedSearch() {}
	private static final org.slf4j.Logger LOG = org.slf4j.LoggerFactory.getLogger("dbcport");
	static void init() {
		Integer seconds = Integer.getInteger("dbcport.seeds"); if (seconds == null) return;
		ServerLifecycleEvents.SERVER_STARTED.register(s -> {
			var set = ((NoiseBasedChunkGenerator) s.overworld().getChunkSource().getGenerator()).generatorSettings().value(); var noises = s.registryAccess().lookupOrThrow(Registries.NOISE); var sea = set.noiseRouter().continents();
			int[] xs = new int[288], zs = new int[288]; for (int i = 0; i < 288; i++) { double a = (i * 5 % 96) / 96D * Math.PI * 2, c = Math.cos(a), d = Math.sin(a), r = (8500 + 300 * (i % 3)) / Math.max(0.92, Math.max(Math.abs(c), Math.abs(d))); xs[i] = (int) (c * r); zs[i] = (int) (d * r); }
			for (long n = 1; n < 4; n++) { var f = Noises.instantiate(noises, new XoroshiroRandomSource(n).forkPositional(), Noises.CONTINENTALNESS); var g = RandomState.createForTesting(noises, n, set).getSampler(sea); StringBuilder o = new StringBuilder(); for (int i = 0; i < 6; i++) o.append(String.format("%.2f/%.2f ", f.get(xs[i] * 0.25, 0, zs[i] * 0.25), g.sampleValue(SamplerContext.EMPTY_UNCACHED, xs[i], 0, zs[i]))); LOG.info("MAKE check {}: {} at {} {}", n, o, xs[1], zs[1]); }
			AtomicLong seed = new AtomicLong(1); AtomicInteger best = new AtomicInteger(288); long end = System.currentTimeMillis() + seconds * 1000L; Thread[] all = new Thread[Runtime.getRuntime().availableProcessors()];
			for (int t = 0; t < all.length; t++) (all[t] = new Thread(() -> { while (System.currentTimeMillis() < end) {
				long n = seed.getAndIncrement(); var f = Noises.instantiate(noises, new XoroshiroRandomSource(n).forkPositional(), Noises.CONTINENTALNESS); int land = 0, b = best.get(); for (int i = 0; i < xs.length && land <= b; i++) if (f.get(xs[i] * 0.25, 0, zs[i] * 0.25) > -0.19F) land++;
				if (land <= b && land < best.get()) { var g = RandomState.createForTesting(noises, n, set).getSampler(sea); land = 0; for (int i = 0; i < xs.length; i++) if (g.sampleValue(SamplerContext.EMPTY_UNCACHED, xs[i], 0, zs[i]) > -0.19F) land++; best.accumulateAndGet(land, Math::min); LOG.info("MAKE seed {} land points {} of 288", n, land); }
			} })).start();
			try { for (Thread t : all) t.join(); } catch (InterruptedException e) { } LOG.info("MAKE looked at {} seeds", seed.get()); s.halt(false);
		});
	}
}
