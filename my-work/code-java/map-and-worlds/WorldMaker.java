package dbcport;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.ChunkPos;

/** Only for making the ready Bedrock world (tools/bedrock_world.py): generates the chunks of the drawing, a square of 15 x 15 at a time, and saves them; the open deep sea is left out. Never runs in a normal game. */
final class WorldMaker {
	private WorldMaker() {}
	private static final org.slf4j.Logger LOG = org.slf4j.LoggerFactory.getLogger("dbcport");
	private static final TicketType TICKET = new TicketType(TicketType.NO_TIMEOUT, TicketType.FLAG_LOADING);
	private record Job(int number, ChunkPos at, CompletableFuture<?> done) {}
	/** Blocks from the middle; the drawing has faded out there. */
	static boolean inside(int x, int z) { return Math.max(Math.hypot(x, z) * 0.92, Math.max(Math.abs(x), Math.abs(z))) < 22400; }
	static void init() {
		String part = System.getProperty("dbcport.make"); if (part == null) return; // "FIRST ROW:LAST ROW:AT ONCE"
		String[] p = part.split(":"); int a = Integer.parseInt(p[0]), b = Integer.parseInt(p[1]), many = Integer.parseInt(p[2]); Path note = Path.of("made.txt");
		List<ChunkPos> all = new ArrayList<>(); List<Job> now = new ArrayList<>(); ArrayDeque<Job> old = new ArrayDeque<>(); int west = p.length > 3 ? Integer.parseInt(p[3]) : -95, east = p.length > 4 ? Integer.parseInt(p[4]) : 95; int[] next = {0, 0, 0}; long[] t = {0, 0};
		for (int r = a; r <= b; r++) for (int i = -95; i <= 95; i++) { int c = (r - a & 1) == 0 ? i : -i; if (c >= west && c <= east && inside(Math.max(0, Math.abs(c * 240) - 120), Math.max(0, Math.abs(r * 240) - 120)) && !WorldMap.open(c, r)) all.add(new ChunkPos(c * 15, r * 15)); }
		try { if (Files.exists(note)) next[0] = Integer.parseInt(Files.readString(note).trim()); } catch (Exception e) { throw new IllegalStateException(e); }
		int from = next[0];
		net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STARTED.register(s -> { // the game saves a block in its usual state by name alone: tools/bedrock_table.py needs to know what is usual
			try { Files.write(Path.of("usual.txt"), net.minecraft.core.registries.BuiltInRegistries.BLOCK.stream().map(x -> x.defaultBlockState().toString()).toList()); } catch (Exception e) { throw new IllegalStateException(e); }
		});
		ServerTickEvents.END_SERVER_TICK.register((MinecraftServer s) -> {
			ServerLevel l = s.overworld(); if (t[0] == 0) t[0] = System.currentTimeMillis();
			for (var it = now.iterator(); it.hasNext();) { Job j = it.next(); if (j.done.isDone()) { Buildings.finish(l, j.at, 7); l.getChunkSource().removeTicketWithRadius(TICKET, j.at, 7); it.remove(); next[1]++; } }
			if (next[1] - next[2] >= 16) { next[2] = next[1]; s.saveAllChunks(true, true, false); } // land is made faster than the game puts it away by itself: without this the memory fills up
			while (now.size() < many && next[0] < all.size() && l.getChunkSource().getLoadedChunksCount() < 9000) { ChunkPos c = all.get(next[0]); now.add(new Job(next[0]++, c, l.getChunkSource().addTicketAndLoadWithRadius(TICKET, c, 7))); }
			long n = System.currentTimeMillis(); if (n - t[1] > 10000) {
				t[1] = n; int safe = now.stream().mapToInt(Job::number).min().orElse(next[0]);
				LOG.info("MAKE {} of {} squares, {} chunks a second, {} loaded", safe, all.size(), next[1] * 225000L / Math.max(1, n - t[0]), l.getChunkSource().getLoadedChunksCount());
				try { Files.writeString(note, "" + Math.max(from, safe - 2)); } catch (Exception e) { throw new IllegalStateException(e); }
			}
			if (now.isEmpty() && next[0] >= all.size() && t[0] > 0) { t[0] = -1; try { Files.writeString(note, "" + all.size()); } catch (Exception e) { throw new IllegalStateException(e); } LOG.info("MAKE finished"); s.halt(false); }
		});
	}
}
