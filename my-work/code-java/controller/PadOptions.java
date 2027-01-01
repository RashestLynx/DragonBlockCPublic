package dbcport.client;

import dbcport.DbcPort;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.Properties;
import net.fabricmc.loader.api.FabricLoader;

/** The player's controller settings, kept in config/dbcport-controller.properties. */
final class PadOptions {
	private PadOptions() {}
	static double speed = 1; static boolean invert, rumble = true, hints = true, more; /** 0: from the controller, 1 Xbox, 2 PlayStation, 3 Switch */ static int names; static final int[] slots = new int[8];
	private static final Path FILE = FabricLoader.getInstance().getConfigDir().resolve("dbcport-controller.properties");
	static {
		Arrays.fill(slots, -1);
		if (Files.exists(FILE)) try (var in = Files.newBufferedReader(FILE)) {
			Properties p = new Properties(); p.load(in); speed = Math.clamp(Double.parseDouble(p.getProperty("speed", "1")), 0.25, 3); invert = Boolean.parseBoolean(p.getProperty("invert")); rumble = !"false".equals(p.getProperty("rumble")); hints = !"false".equals(p.getProperty("hints")); more = Boolean.parseBoolean(p.getProperty("more")); names = Math.clamp(Integer.parseInt(p.getProperty("names", "0")), 0, 3);
			String[] s = p.getProperty("attacks", "").split(","); for (int i = 0; i < 8 && i < s.length; i++) if (!s[i].isBlank()) slots[i] = Integer.parseInt(s[i].trim());
		} catch (Exception e) { Pad.LOG.warn("Controller settings could not be read", e); }
	}
	static void save() {
		Properties p = new Properties(); p.setProperty("speed", "" + speed); p.setProperty("invert", "" + invert); p.setProperty("rumble", "" + rumble); p.setProperty("hints", "" + hints); p.setProperty("more", "" + more); p.setProperty("names", "" + names); p.setProperty("attacks", String.join(",", Arrays.stream(slots).mapToObj(String::valueOf).toList()));
		try { Files.createDirectories(FILE.getParent()); try (var out = Files.newBufferedWriter(FILE)) { p.store(out, "Dragon Block C port: controller"); } } catch (Exception e) { Pad.LOG.warn("Controller settings could not be saved", e); }
	}
}
