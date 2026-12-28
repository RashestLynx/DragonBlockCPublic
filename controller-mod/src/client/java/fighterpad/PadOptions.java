package fighterpad;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;
import net.fabricmc.loader.api.FabricLoader;

/** Kept in config/fighter-pad.properties. */
final class PadOptions {
	private PadOptions() {}
	static double speed = 1; static boolean invert, rumble = true, hints = true; /** 0: from the controller, 1 Xbox, 2 PlayStation, 3 Switch */ static int names;
	private static final Path FILE = FabricLoader.getInstance().getConfigDir().resolve("fighter-pad.properties");
	static {
		if (Files.exists(FILE)) try (var in = Files.newBufferedReader(FILE)) {
			Properties p = new Properties(); p.load(in); speed = Math.clamp(Double.parseDouble(p.getProperty("speed", "1")), 0.25, 3); invert = Boolean.parseBoolean(p.getProperty("invert")); rumble = !"false".equals(p.getProperty("rumble")); hints = !"false".equals(p.getProperty("hints")); names = Math.clamp(Integer.parseInt(p.getProperty("names", "0")), 0, 3);
		} catch (Exception e) { Pad.LOG.warn("Settings could not be read", e); }
	}
	static void save() {
		Properties p = new Properties(); p.setProperty("speed", "" + speed); p.setProperty("invert", "" + invert); p.setProperty("rumble", "" + rumble); p.setProperty("hints", "" + hints); p.setProperty("names", "" + names);
		try { Files.createDirectories(FILE.getParent()); try (var out = Files.newBufferedWriter(FILE)) { p.store(out, "Fighter Pad"); } } catch (Exception e) { Pad.LOG.warn("Settings could not be saved", e); }
	}
}
