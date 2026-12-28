package fighterpad;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.Properties;
import java.util.Set;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;

/** What every button does. Lines of config/fighter-pad-binds.properties: "LT+Y=key.swapOffhand". The name of a key is the one other mods and options.txt use. */
final class Binds {
	private Binds() {}
	static final String[] PRESETS = {"fighter", "classic"};
	private static final String[] BUTTONS = {"A", "B", "X", "Y", "BACK", "", "START", "LS", "RS", "LB", "RB", "UP", "DOWN", "LEFT", "RIGHT"};
	private static final String[] LAYERS = {"", "LT+", "RT+", "LT+RT+"};
	private static final Set<String> REPEATS = Set.of("key.drop"), OWN = Set.of("jump", "sprint", "sneak", "slot_next", "slot_previous", "pause", "controller_menu");
	private static final Path FILE = FabricLoader.getInstance().getConfigDir().resolve("fighter-pad-binds.properties");
	private static final Map<String, String> map = new HashMap<>(); private static final boolean[] used = new boolean[4]; private static Map<String, KeyMapping> keys;
	static { if (!load()) preset(PRESETS[0]); }

	private static boolean load() {
		if (!Files.exists(FILE)) return false;
		try (var in = Files.newBufferedReader(FILE)) { Properties p = new Properties(); p.load(in); take(p); return true; } catch (Exception e) { Pad.LOG.warn("The binds could not be read", e); return false; }
	}
	private static void take(Properties p) {
		map.clear(); java.util.Arrays.fill(used, false);
		for (String k : p.stringPropertyNames()) { String b = k.toUpperCase(Locale.ROOT).replace(" ", ""), v = p.getProperty(k).trim(); if (v.isEmpty()) continue; map.put(b, v); if (b.contains("+")) { used[1] |= b.startsWith("LT+"); used[2] |= b.contains("RT+"); } }
	}
	/** Writes one of the layouts that come with the mod to the file and uses it. */
	static void preset(String name) {
		try (var in = Binds.class.getResourceAsStream("/assets/fighterpad/binds/" + name + ".properties")) { byte[] b = in.readAllBytes(); Files.createDirectories(FILE.getParent()); if (Files.exists(FILE)) Files.copy(FILE, FILE.resolveSibling("fighter-pad-binds.old.properties"), java.nio.file.StandardCopyOption.REPLACE_EXISTING); Files.write(FILE, b); } catch (Exception e) { Pad.LOG.warn("The binds could not be written", e); }
		load();
	}
	static boolean again() { return load(); }
	/** Whether anything lies on this trigger (1 left, 2 right). */
	static boolean layer(int t) { return used[t]; }
	static String button(int b) { return b == Pad.LT ? "LT" : b == Pad.RT ? "RT" : BUTTONS[b]; }
	static String of(int layer, int b) { return map.getOrDefault(LAYERS[layer] + button(b), ""); }
	static String layerName(int l) { String a = Pad.name(Pad.LT), b = Pad.name(Pad.RT); return l == 1 ? a : l == 2 ? b : a + " + " + b; }
	static boolean repeats(String a) { return REPEATS.contains(a); }
	/** A key of the game or of any mod, by its name. */
	static KeyMapping key(String a) {
		if (keys == null) { keys = new HashMap<>(); for (KeyMapping k : Minecraft.getInstance().options.keyMappings) keys.put(k.getName(), k); for (String v : map.values()) if (!OWN.contains(v) && !keys.containsKey(v)) Pad.LOG.info("No key is called {} (its mod is not installed)", v); }
		return keys.get(a);
	}
	static String title(String a) {
		if (a.isEmpty()) return "-"; if (OWN.contains(a)) return Component.translatable("fighterpad.do." + a).getString(); KeyMapping k = key(a); return k == null ? "-" : Component.translatable(k.getName()).getString();
	}
}
