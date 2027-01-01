package dbcport.client;

import com.mojang.blaze3d.platform.NativeImage;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;

/** Finds the eyes on a player's own skin, so that only the irises change colour in the forms. A place is twice the row (0 the usual one, 1 one lower, 2 one higher) and 1 more when the irises stand close together. */
public final class Eyes {
	private static final Map<Identifier, Integer> FOUND = new ConcurrentHashMap<>();
	private static final int[] ROWS = {12, 13, 11};
	private Eyes() {}
	/** Every skin that is loaded from the player's account passes here. */
	public static void learn(Identifier skin, NativeImage image) { FOUND.put(skin, find(image)); }
	/** Where this skin has its eyes; skins that come with the game are read from their files. */
	static int of(Identifier skin) {
		return FOUND.computeIfAbsent(skin, k -> {
			var r = Minecraft.getInstance().getResourceManager().getResource(k); if (r.isEmpty()) return 0;
			try (var in = r.get().open(); NativeImage im = NativeImage.read(in)) { return find(im); } catch (java.io.IOException e) { return 0; }
		});
	}
	/** The white of the eyes gives them away: beside it, on both halves of the face, is the iris. */
	static int find(NativeImage im) {
		int k = im.getWidth() / 64; if (k < 1 || im.getHeight() < 16 * k) return 0;
		for (int r = 0; r < 3; r++) {
			boolean[] w = new boolean[8]; for (int x = 0; x < 8; x++) w[x] = white(im.getPixel((8 + x) * k + k / 2, ROWS[r] * k + k / 2));
			if (!w[2] && !w[5] && (w[1] && w[6] || w[3] && w[4])) return r * 2 + 1; if (!w[1] && !w[6] && (w[0] && w[7] || w[2] && w[5])) return r * 2;
		}
		return 0;
	}
	private static boolean white(int c) { int a = c >> 16 & 255, b = c >> 8 & 255, d = c & 255, low = Math.min(a, Math.min(b, d)); return low > 190 && Math.max(a, Math.max(b, d)) - low < 40; }
}
