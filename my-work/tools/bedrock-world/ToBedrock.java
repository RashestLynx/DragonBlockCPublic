import java.io.*; import java.nio.*; import java.nio.channels.FileChannel; import java.nio.charset.StandardCharsets; import java.nio.file.*; import java.util.*; import java.util.concurrent.*; import java.util.concurrent.atomic.*; import java.util.zip.*;

/** Carries the drawn world from the Java version's save to a Bedrock database. Steps (see tools/bedrock_world.py):
 *  states REGIONFOLDER OUT.txt            lists every block state that occurs
 *  chunks REGION.mca ENTITIES.mca|- TABLE.txt STORE  turns the finished chunks of one region file into ready database blocks, appended to STORE.bin and STORE.idx
 *  sea MAP.gz TABLE.txt STORE              writes the open deep sea, which is not taken from the Java version
 *  db STORE... OUTFOLDER                   puts all of it in order as a LevelDB database */
public class ToBedrock {
	// ---- reading the Java version's files ----
	static Object tag(DataInput in, int t) throws IOException {
		switch (t) {
			case 1: return in.readByte(); case 2: return in.readShort(); case 3: return in.readInt(); case 4: return in.readLong(); case 5: return in.readFloat(); case 6: return in.readDouble();
			case 7: { byte[] b = new byte[in.readInt()]; in.readFully(b); return b; } case 8: return in.readUTF();
			case 9: { int e = in.readByte(), n = in.readInt(); List<Object> l = new ArrayList<>(Math.max(0, n)); for (int i = 0; i < n; i++) l.add(tag(in, e)); return l; }
			case 10: { Map<String, Object> m = new LinkedHashMap<>(); for (int e; (e = in.readByte()) != 0;) { String k = in.readUTF(); m.put(k, tag(in, e)); } return m; }
			case 11: { int[] a = new int[in.readInt()]; for (int i = 0; i < a.length; i++) a[i] = in.readInt(); return a; } case 12: { long[] a = new long[in.readInt()]; for (int i = 0; i < a.length; i++) a[i] = in.readLong(); return a; }
			default: throw new IOException("tag " + t);
		}
	}
	@SuppressWarnings("unchecked") static Map<String, Object> map(Object o) { return (Map<String, Object>) o; }
	@SuppressWarnings("unchecked") static List<Object> list(Object o) { return o == null ? List.of() : (List<Object>) o; }
	static int num(Object o) { return ((Number) o).intValue(); }
	static List<Map<String, Object>> region(Path f) throws Exception {
		List<Map<String, Object>> all = new ArrayList<>(); if (!Files.exists(f) || Files.size(f) < 8192) return all; byte[] d = Files.readAllBytes(f); ByteBuffer b = ByteBuffer.wrap(d);
		for (int i = 0; i < 1024; i++) { int o = b.getInt(i * 4) >>> 8; if (o == 0) continue; int n = b.getInt(o * 4096), c = d[o * 4096 + 4]; if (c != 2) throw new IOException("compression " + c + " in " + f); DataInputStream in = new DataInputStream(new BufferedInputStream(new InflaterInputStream(new ByteArrayInputStream(d, o * 4096 + 5, n - 1)), 65536)); in.readByte(); in.readUTF(); all.add(map(tag(in, 10))); }
		return all;
	}
	static String state(Object p) {
		if (p instanceof String s) return s; Map<String, Object> m = map(p); if (m.get("") instanceof String s) return s; String id = (String) (m.containsKey("id") ? m.get("id") : m.get("Name")); Object q = m.containsKey("properties") ? m.get("properties") : m.get("Properties"); if (q == null) return id;
		TreeMap<String, Object> t = new TreeMap<>(map(q)); StringBuilder s = new StringBuilder(id).append('['); t.forEach((k, v) -> s.append(k).append('=').append(v).append(',')); s.setCharAt(s.length() - 1, ']'); return s.toString();
	}
	static String plain(Object p) { return p instanceof String s ? s : state(p); }
	static int[] unpack(long[] a, int size, int bits, int count) { int[] o = new int[count]; if (a == null || size == 1) return o; int per = 64 / bits; long m = (1L << bits) - 1; for (int i = 0; i < count; i++) o[i] = (int) (a[i / per] >>> i % per * bits & m); return o; }
	static int bits(int n) { return 32 - Integer.numberOfLeadingZeros(Math.max(1, n - 1)); }
	// ---- the table: "java state \t hex of the Bedrock palette entry \t 1 when it stands in water", "biome \t number", made by tools/bedrock_table.py ----
	static final Map<String, Integer> INDEX = new HashMap<>(), BIOME = new HashMap<>(); static final List<byte[]> ENTRY = new ArrayList<>(); static final List<Boolean> WET = new ArrayList<>(); static final Map<String, Integer> SAME = new HashMap<>(); static int AIR, WATER; static final ConcurrentHashMap<String, LongAdder> MISSING = new ConcurrentHashMap<>();
	static int entry(String hex) { return SAME.computeIfAbsent(hex, h -> { ENTRY.add(HexFormat.of().parseHex(h)); return ENTRY.size() - 1; }); }
	static final List<int[]> STATE = new ArrayList<>();
	static void table(Path f) throws IOException { for (String l : Files.readAllLines(f)) { String[] p = l.split("\t"); if (p[0].equals("B")) BIOME.put(p[1], Integer.parseInt(p[2])); else { INDEX.put(p[1], STATE.size()); STATE.add(new int[]{entry(p[2]), p[3].equals("1") ? 1 : 0}); } } AIR = STATE.get(INDEX.get("minecraft:air"))[0]; WATER = STATE.get(INDEX.get("minecraft:water[level=0]"))[0]; }
	static int[] of(String s) { Integer i = INDEX.get(s); if (i == null) { MISSING.computeIfAbsent(s, k -> new LongAdder()).increment(); i = INDEX.get("minecraft:air"); } return STATE.get(i); }
	// ---- writing Bedrock's chunk parts ----
	static final class Out extends ByteArrayOutputStream { void i16(int v) { write(v); write(v >> 8); } void i32(int v) { i16(v); i16(v >> 16); } void all(byte[] b) { write(b, 0, b.length); } void var(long v) { while (v >= 128) { write((int) (v & 127 | 128)); v >>>= 7; } write((int) v); } }
	static final int[] SIZES = {1, 2, 3, 4, 5, 6, 8, 16};
	static void words(Out o, int[] v, int n, int flag) {
		int need = bits(n), b = 16; for (int s : SIZES) if (s >= need) { b = s; break; } int per = 32 / b; o.write(b << 1 | flag); for (int i = 0; i < 4096; i += per) { int w = 0; for (int k = 0; k < per && i + k < 4096; k++) w |= v[i + k] << k * b; o.i32(w); }
	}
	/** One layer of blocks: numbers of palette entries in Bedrock's order (x, z, y). */
	static void layer(Out o, int[] v) { int[] seen = new int[64]; int n = 0; int[] w = new int[4096]; Map<Integer, Integer> m = new HashMap<>(); int last = -1, lastN = 0; for (int i = 0; i < 4096; i++) { if (v[i] != last) { last = v[i]; Integer k = m.get(last); if (k == null) { k = n; m.put(last, n); if (n == seen.length) seen = Arrays.copyOf(seen, n * 2); seen[n++] = last; } lastN = k; } w[i] = lastN; } words(o, w, n, 0); o.i32(n); for (int i = 0; i < n; i++) o.all(ENTRY.get(seen[i])); }
	static byte[] section(int y, int[] a, int[] b) { Out o = new Out(); o.write(9); o.write(b == null ? 1 : 2); o.write(y); layer(o, a); if (b != null) layer(o, b); return o.toByteArray(); }
	static byte[] key(int x, int z, int... more) { ByteBuffer b = ByteBuffer.allocate(8 + more.length).order(ByteOrder.LITTLE_ENDIAN).putInt(x).putInt(z); for (int m : more) b.put((byte) m); return b.array(); }
	static byte[] rows(TreeMap<byte[], byte[]> t) { Out o = new Out(); t.forEach((k, v) -> { o.var(0); o.var(k.length + 8); o.var(v.length); o.all(k); o.write(1); for (int i = 0; i < 7; i++) o.write(i == 0 ? 1 : 0); o.all(v); }); o.i32(0); o.i32(1); return o.toByteArray(); }
	/** Pressed together the way Bedrock does it, with the check number at the end. */
	static byte[] finish(byte[] raw) { Deflater d = new Deflater(6, true); d.setInput(raw); d.finish(); byte[] b = new byte[raw.length + 64]; int n = 0; while (!d.finished()) { n += d.deflate(b, n, b.length - n); if (n == b.length) b = Arrays.copyOf(b, n * 2); } d.end(); b = Arrays.copyOf(b, n + 5); b[n] = 4; CRC32C c = new CRC32C(); c.update(b, 0, n + 1); int v = (int) c.getValue(); v = (v >>> 15 | v << 17) + 0xa282ead8; for (int i = 0; i < 4; i++) b[n + 1 + i] = (byte) (v >>> i * 8); return b; }
	static final Comparator<byte[]> ORDER = Arrays::compareUnsigned;
	record Done(byte[] first, byte[] last, byte[] data, List<byte[]> extra) {}
	static Done done(TreeMap<byte[], byte[]> t, List<byte[]> extra) { return new Done(t.firstKey(), t.lastKey(), finish(rows(t)), extra); }

	static Done chunk(Map<String, Object> c, List<Object> mobs, Box box) {
		int cx = num(c.get("xPos")), cz = num(c.get("zPos")); TreeMap<byte[], byte[]> t = new TreeMap<>(ORDER); int[][] bio = new int[24][]; Map<Integer, int[]> blocks = new HashMap<>(); Map<Integer, List<String>> names = new HashMap<>();
		for (Object so : list(c.get("sections"))) {
			Map<String, Object> s = map(so); int y = num(s.get("Y")); if (y < -4 || y > 19) continue; Map<String, Object> bs = map(s.get("block_states"));
			if (bs != null) {
				List<Object> p = list(bs.get("palette")); int[] v = unpack((long[]) bs.get("data"), p.size(), Math.max(4, bits(p.size())), 4096); int[][] e = new int[p.size()][]; List<String> nm = new ArrayList<>(); boolean any = false, wet = false; for (int i = 0; i < e.length; i++) { String q = state(p.get(i)); nm.add(q); e[i] = of(q); if (Boolean.getBoolean("stone") && e[i][0] != AIR) e[i] = of("minecraft:stone"); any |= e[i][0] != AIR; wet |= e[i][1] == 1; }
				blocks.put(y, v); names.put(y, nm); if (any) { int[] a = new int[4096], b = wet ? new int[4096] : null; for (int i = 0; i < 4096; i++) { int[] q = e[v[i]]; int k = (i & 15) << 8 | (i >> 4 & 15) << 4 | i >> 8; a[k] = q[0]; if (wet) b[k] = q[1] == 1 ? WATER : AIR; } t.put(key(cx, cz, 0x2f, y), section(y, a, b)); }
			}
			Map<String, Object> bm = map(s.get("biomes")); if (bm != null) { List<Object> p = list(bm.get("palette")); int[] v = unpack((long[]) bm.get("data"), p.size(), bits(p.size()), 64); int[] o = new int[64]; for (int i = 0; i < 64; i++) { String q = plain(p.get(v[i])); Integer id = BIOME.get(q); if (id == null) { MISSING.computeIfAbsent("biome " + q, k -> new LongAdder()).increment(); id = 1; } o[i] = id; } bio[y + 4] = o; }
		}
		Map<String, Object> hm = map(c.get("Heightmaps")); int[] h = unpack((long[]) hm.get("MOTION_BLOCKING"), 2, 9, 256); if (Boolean.getBoolean("nobio")) { bio = new int[24][]; bio[0] = new int[64]; Arrays.fill(bio[0], Integer.getInteger("biome", 0)); } if (Boolean.getBoolean("noh")) Arrays.fill(h, 127); t.put(key(cx, cz, 0x2b), data3d(h, bio));
		t.put(key(cx, cz, 0x2c), new byte[]{0x2a}); t.put(key(cx, cz, 0x36), new byte[]{2, 0, 0, 0}); t.put(key(cx, cz, 0x41), new byte[]{0});
		Out be = new Out(); Set<Long> had = new HashSet<>(); for (Object o : list(c.get("block_entities"))) { Map<String, Object> m = map(o); int x = num(m.get("x")), y = num(m.get("y")), z = num(m.get("z")); had.add((long) y << 8 | (x & 15) << 4 | z & 15); box.write(be, m, at(blocks, names, x, y, z)); }
		// Blocks that carry extra data in Bedrock only
		for (var en : names.entrySet()) { List<String> nm = en.getValue(); boolean[] need = new boolean[nm.size()]; boolean any = false; for (int i = 0; i < need.length; i++) any |= need[i] = box.extra(nm.get(i)); if (!any) continue; int[] v = blocks.get(en.getKey()); for (int i = 0; i < 4096; i++) if (need[v[i]]) { int x = i & 15, z = i >> 4 & 15, y = (i >> 8) + en.getKey() * 16; if (had.add((long) y << 8 | x << 4 | z)) box.write(be, Map.of("x", cx * 16 + x, "y", y, "z", cz * 16 + z, "id", ""), nm.get(v[i])); } }
		if (be.size() > 0 && !Boolean.getBoolean("nobox")) t.put(key(cx, cz, 0x31), be.toByteArray());
		List<byte[]> extra = new ArrayList<>(); if (mobs != null) box.mobs(cx, cz, mobs, extra); return done(t, extra);
	}
	static String at(Map<Integer, int[]> b, Map<Integer, List<String>> n, int x, int y, int z) { int[] v = b.get(y >> 4); return v == null ? "minecraft:air" : n.get(y >> 4).get(v[(y & 15) << 8 | (z & 15) << 4 | x & 15]); }
	static byte[] data3d(int[] h, int[][] bio) {
		Out o = new Out(); for (int i = 0; i < 256; i++) o.i16(h[i]); int[] old = null; int top = 0; for (int y = 1; y < 24; y++) if (bio[y] != null && !Arrays.equals(bio[y], bio[y - 1] == null ? bio[top] : bio[y - 1])) top = y; if (bio[top] != null && Arrays.stream(bio[top]).distinct().count() > 1) top = 23;
		for (int y = 0; y < 24; y++) {
			int[] b = bio[y] == null ? old : bio[y]; if (b == null) b = new int[64]; if (y > top) { o.write(0xff); continue; } /* this mark means: like the one below, up to the sky; anywhere else the server freezes on it */ old = b; List<Integer> p = new ArrayList<>(); int[] w = new int[4096]; int[] q = new int[64]; for (int i = 0; i < 64; i++) { int k = p.indexOf(b[i]); if (k < 0) { k = p.size(); p.add(b[i]); } q[i] = k; }
			if (p.size() == 1) { o.write(1); o.i32(p.get(0)); continue; } for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) for (int k = 0; k < 16; k++) w[x << 8 | z << 4 | k] = q[(k >> 2) << 4 | (z >> 2) << 2 | x >> 2]; words(o, w, p.size(), 1); o.i32(p.size()); for (int i : p) o.i32(i);
		}
		return o.toByteArray();
	}
	// ---- what stands in chests, on signs and so on, and who lives here ----
	static final class Nbt { final Out o = new Out(); Nbt name(int t, String n) { o.write(t); str(n); return this; } void str(String s) { byte[] b = s.getBytes(StandardCharsets.UTF_8); o.i16(b.length); o.all(b); } Nbt b(String n, int v) { name(1, n); o.write(v); return this; } Nbt s(String n, int v) { name(2, n); o.i16(v); return this; } Nbt i(String n, int v) { name(3, n); o.i32(v); return this; } Nbt l(String n, long v) { name(4, n); o.i32((int) v); o.i32((int) (v >> 32)); return this; } Nbt f(String n, float v) { name(5, n); o.i32(Float.floatToIntBits(v)); return this; } Nbt t(String n, String v) { name(8, n); str(v); return this; } Nbt none(String n) { name(9, n); o.write(0); o.i32(0); return this; } Nbt floats(String n, float... v) { name(9, n); o.write(5); o.i32(v.length); for (float x : v) o.i32(Float.floatToIntBits(x)); return this; } Nbt texts(String n, String... v) { name(9, n); o.write(8); o.i32(v.length); for (String x : v) str(x); return this; } Nbt open(String n) { return name(10, n); } Nbt end() { o.write(0); return this; } }
	static final class Box {
		static final AtomicInteger COUNT = new AtomicInteger(); final ConcurrentHashMap<String, LongAdder> odd = new ConcurrentHashMap<>(); int start;
		static final Map<String, Integer> COLOR = new HashMap<>(); static { String[] c = {"white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black"}; for (int i = 0; i < 16; i++) COLOR.put(c[i], i); }
		static final Map<String, String> KIND = Map.ofEntries(Map.entry("chest", "Chest"), Map.entry("trapped_chest", "Chest"), Map.entry("barrel", "Barrel"), Map.entry("furnace", "Furnace"), Map.entry("smoker", "Smoker"), Map.entry("blast_furnace", "BlastFurnace"), Map.entry("dispenser", "Dispenser"), Map.entry("dropper", "Dropper"), Map.entry("hopper", "Hopper"), Map.entry("brewing_stand", "BrewingStand"), Map.entry("lectern", "Lectern"), Map.entry("bell", "Bell"), Map.entry("campfire", "Campfire"), Map.entry("soul_campfire", "Campfire"), Map.entry("bee_nest", "Beehive"), Map.entry("beehive", "Beehive"), Map.entry("enchanting_table", "EnchantTable"), Map.entry("spore_blossom", "SporeBlossom"), Map.entry("sculk_catalyst", "SculkCatalyst"), Map.entry("sculk_sensor", "SculkSensor"), Map.entry("sculk_shrieker", "SculkShrieker"), Map.entry("spawner", "MobSpawner"), Map.entry("trial_spawner", "TrialSpawner"), Map.entry("vault", "Vault"), Map.entry("decorated_pot", "DecoratedPot"), Map.entry("suspicious_sand", "BrushableBlock"), Map.entry("suspicious_gravel", "BrushableBlock"), Map.entry("comparator", "Comparator"), Map.entry("cauldron", "Cauldron"), Map.entry("water_cauldron", "Cauldron"), Map.entry("creaking_heart", "CreakingHeart"), Map.entry("potent_sulfur", "PotentSulfurBlock"));
		static String base(String s) { int i = s.indexOf('['); return (i < 0 ? s : s.substring(0, i)).replace("minecraft:", ""); }
		boolean extra(String s) { String b = base(s); return b.equals("spore_blossom") || b.equals("cauldron") || b.equals("water_cauldron") || b.endsWith("_bed") || b.startsWith("potted_") || b.equals("flower_pot") || b.equals("bell") || b.endsWith("_banner") || b.endsWith("_skull"); }
		static String loot(String j) { String s = j.replace("minecraft:", ""); if (s.startsWith("archaeology/")) return "loot_tables/entities/" + s.substring(12) + "_brushable_block.json"; if (s.startsWith("chests/village/")) { s = s.replace("chests/village/village_", "chests/village/village_"); } return "loot_tables/" + LOOT.getOrDefault(s, s) + ".json"; }
		static final Map<String, String> LOOT = new HashMap<>();
		void write(Out out, Map<String, Object> m, String block) {
			String b = base(block), id = KIND.get(b); if (b.endsWith("_bed")) id = "Bed"; else if (b.startsWith("potted_") || b.equals("flower_pot")) id = "FlowerPot"; else if (b.endsWith("_banner")) id = "Banner"; else if (b.endsWith("_skull") || b.endsWith("_head")) id = "Skull"; else if (b.endsWith("copper_chest")) id = "Chest"; else if (b.endsWith("_sign")) id = b.contains("hanging") ? "HangingSign" : "Sign"; if (id == null) { odd.computeIfAbsent("block entity " + m.get("id") + " " + b, k -> new LongAdder()).increment(); return; }
			Nbt n = new Nbt(); n.open("").i("BlockEntityVersion", 0).t("id", id).i("x", num(m.get("x"))).i("y", num(m.get("y"))).i("z", num(m.get("z"))).b("isMovable", 1); String lt = (String) m.get("LootTable"); int seed = m.get("LootTableSeed") instanceof Number q ? q.intValue() : 0;
			switch (id) {
				case "Bed" -> n.b("color", COLOR.getOrDefault(b.replace("_bed", ""), 14));
				case "MobSpawner" -> { String e = "minecraft:zombie"; try { e = (String) map(map(m.get("SpawnData")).get("entity")).get("id"); } catch (Exception x) { odd.computeIfAbsent("spawner without a creature", k -> new LongAdder()).increment(); } n.t("EntityIdentifier", e).s("Delay", 20).s("MinSpawnDelay", 200).s("MaxSpawnDelay", 800).s("SpawnCount", 4).s("SpawnRange", 4).s("MaxNearbyEntities", 6).s("RequiredPlayerRange", 16).f("DisplayEntityWidth", .8F).f("DisplayEntityHeight", 1.8F).f("DisplayEntityScale", 1F); }
				case "BrushableBlock" -> { n.t("type", "minecraft:" + b).i("brush_count", 0).b("brush_direction", 6); if (lt != null) n.t("LootTable", loot(lt)).i("LootTableSeed", seed); }
				case "FlowerPot" -> { byte[] e = POT.get(b); if (e != null) { n.open("PlantBlock"); n.o.write(e, 3, e.length - 3); } }
				case "DecoratedPot" -> { n.b("animation", 0).texts("sherds", sherds(m.get("sherds"))); if (lt != null) n.t("LootTable", loot(lt)).i("LootTableSeed", seed); }
				case "TrialSpawner" -> { String c = String.valueOf(m.get("normal_config")), o = String.valueOf(m.get("ominous_config")); n.t("normal_config", c).t("ominous_config", o).i("required_player_range", 14); }
				case "Vault" -> { boolean om = block.contains("ominous=true"); n.open("config").f("activation_range", 4F).f("deactivation_range", 4.5F).t("loot_table", "loot_tables/chests/trial_chambers/reward" + (om ? "_ominous" : "") + ".json").t("override_loot_table_to_display", "").open("key_item").b("Count", 1).s("Damage", 0).t("Name", om ? "minecraft:ominous_trial_key" : "minecraft:trial_key").b("WasPickedUp", 0).end().end(); }
				case "Cauldron" -> n.s("PotionId", -1).s("PotionType", -1).none("Items"); case "Skull" -> n.b("SkullType", b.startsWith("wither") ? 1 : b.startsWith("skeleton") ? 0 : 2).f("Rotation", 0F).b("MouthMoving", 0).i("MouthTickCount", 0); case "Banner" -> n.i("Base", 0).i("Type", b.contains("white") ? 1 : 0);
				case "Chest", "Barrel", "Dispenser", "Dropper", "Hopper", "Furnace", "Smoker", "BlastFurnace", "BrewingStand" -> { n.none("Items"); if (id.equals("Chest") || id.equals("Barrel")) n.b("Findable", 0); if (lt != null) n.t("LootTable", loot(lt)).i("LootTableSeed", seed); pair(n, block, num(m.get("x")), num(m.get("z"))); }
				default -> {}
			}
			n.end(); out.all(n.o.toByteArray());
		}
		static String[] sherds(Object o) { String[] r = {"minecraft:brick", "minecraft:brick", "minecraft:brick", "minecraft:brick"}; if (o instanceof Map<?, ?> m) { int i = 0; for (String k : new String[]{"back", "left", "right", "front"}) { if (m.get(k) instanceof String s) r[i] = s; i++; } } else if (o instanceof List<?> l) for (int i = 0; i < Math.min(4, l.size()); i++) r[i] = l.get(i).toString(); return r; }
		static void pair(Nbt n, String s, int x, int z) { if (!s.contains("type=left") && !s.contains("type=right")) return; boolean left = s.contains("type=left"); int dx = 0, dz = 0; if (s.contains("facing=north")) dx = left ? 1 : -1; else if (s.contains("facing=south")) dx = left ? -1 : 1; else if (s.contains("facing=east")) dz = left ? 1 : -1; else dz = left ? -1 : 1; n.i("pairx", x + dx).i("pairz", z + dz).b("pairlead", left ? 1 : 0); }
		static final Map<String, byte[]> POT = new HashMap<>();
		static final Map<String, String> MOB = Map.ofEntries(Map.entry("villager", "villager_v2"), Map.entry("zombie_villager", "zombie_villager_v2"), Map.entry("iron_golem", "iron_golem"), Map.entry("cat", "cat"), Map.entry("pillager", "pillager"), Map.entry("vindicator", "vindicator"), Map.entry("evoker", "evocation_illager"), Map.entry("allay", "allay"), Map.entry("witch", "witch"), Map.entry("elder_guardian", "elder_guardian"), Map.entry("drowned", "drowned"));
		void mobs(int cx, int cz, List<Object> all, List<byte[]> extra) {
			Out dig = new Out(); for (Object o : all) {
				Map<String, Object> m = map(o); String j = String.valueOf(m.get("id")).replace("minecraft:", ""), e = MOB.get(j); if (e == null) continue; List<Object> p = list(m.get("Pos")); float x = ((Number) p.get(0)).floatValue(), y = ((Number) p.get(1)).floatValue(), z = ((Number) p.get(2)).floatValue(); if (Math.floorDiv((int) Math.floor(x), 16) != cx || Math.floorDiv((int) Math.floor(z), 16) != cz) continue;
				int k = COUNT.incrementAndGet(); ByteBuffer id = ByteBuffer.allocate(8).putInt(start).putInt(k); byte[] a = ByteBuffer.allocate(19).put("actorprefix".getBytes()).put(id.array()).array(); boolean baby = m.get("Age") instanceof Number q && q.intValue() < 0;
				Nbt n = new Nbt(); n.open("").t("identifier", "minecraft:" + e); List<String> d = new ArrayList<>(List.of("+minecraft:" + e)); if (e.equals("villager_v2")) d.addAll(baby ? List.of("+baby") : List.of("+adult", "+unskilled")); n.texts("definitions", d.toArray(String[]::new)).floats("Pos", x, y, z).floats("Rotation", 0F, 0F).floats("Motion", 0F, 0F, 0F).l("UniqueID", ((long) -start << 32) + k).b("Persistent", 1).b("IsBaby", baby ? 1 : 0).b("OnGround", 1).i("Variant", 0).i("MarkVariant", 0).i("SkinID", k % 6).end();
				extra.add(a); extra.add(n.o.toByteArray()); dig.all(id.array());
			}
			if (dig.size() > 0) { extra.add(ByteBuffer.allocate(12).put("digp".getBytes()).put(key(cx, cz)).array()); extra.add(dig.toByteArray()); }
		}
	}
	// ---- a store: finished blocks one after another, and where they are ----
	static void save(Path store, List<Done> all) throws IOException {
		try (var d = new BufferedOutputStream(Files.newOutputStream(Path.of(store + ".bin")), 1 << 20); var x = new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(Path.of(store + ".idx")))); var e = new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(Path.of(store + ".ext"))))) {
			long at = 0; for (Done q : all) { d.write(q.data); x.write(q.last, 0, 8); x.writeByte(q.first.length - 8); x.write(q.first, 8, q.first.length - 8); x.writeByte(q.last.length - 8); x.write(q.last, 8, q.last.length - 8); x.writeLong(at); x.writeInt(q.data.length); at += q.data.length; for (byte[] b : q.extra) { e.writeInt(b.length); e.write(b); } }
		}
	}
	record Row(byte[] key, byte[] first, byte[] last, int file, long at, int size) {}
	static final class Table {
		final int number; final OutputStream o; final Path f; long at; final Out index = new Out(); int n; final List<Integer> starts = new ArrayList<>(); byte[] first, last;
		Table(Path dir, int number) throws IOException { this.number = number; f = dir.resolve(String.format("%06d.ldb", number)); o = new BufferedOutputStream(Files.newOutputStream(f), 1 << 20); }
		void add(byte[] a, byte[] b, byte[] data) throws IOException { if (first == null) first = a; last = b; starts.add(index.size()); Out h = new Out(); h.var(at); h.var(data.length - 5); index.var(0); index.var(b.length + 8); index.var(h.size()); index.all(b); index.write(1); index.write(1); for (int i = 0; i < 6; i++) index.write(0); index.all(h.toByteArray()); o.write(data); at += data.length; }
		void close() throws IOException { Out e = new Out(); e.i32(0); e.i32(1); byte[] meta = finish(e.toByteArray()); for (int s : starts) index.i32(s); index.i32(starts.size()); byte[] ix = finish(index.toByteArray()); Out f = new Out(); f.var(at); f.var(meta.length - 5); f.var(at + meta.length); f.var(ix.length - 5); while (f.size() < 40) f.write(0); f.i32(0x8b80fb57); f.i32(0xdb477524); o.write(meta); o.write(ix); o.write(f.toByteArray()); at += meta.length + ix.length + 48; o.close(); }
	}
	static void inner(Out o, byte[] k) { o.var(k.length + 8); o.all(k); o.write(1); o.write(1); for (int i = 0; i < 6; i++) o.write(0); }
	static void db(List<Path> stores, Path out) throws Exception {
		Files.createDirectories(out); List<Row> rows = new ArrayList<>(); TreeMap<byte[], byte[]> extra = new TreeMap<>(ORDER); FileChannel[] ch = new FileChannel[stores.size()];
		for (int i = 0; i < stores.size(); i++) {
			ch[i] = FileChannel.open(Path.of(stores.get(i) + ".bin")); try (var in = new DataInputStream(new BufferedInputStream(Files.newInputStream(Path.of(stores.get(i) + ".idx")), 1 << 20))) { while (true) { byte[] k = new byte[8]; if (in.readNBytes(k, 0, 8) < 8) break; byte[] a = Arrays.copyOf(k, 8 + in.readByte()); in.readFully(a, 8, a.length - 8); byte[] b = Arrays.copyOf(k, 8 + in.readByte()); in.readFully(b, 8, b.length - 8); rows.add(new Row(k, a, b, i, in.readLong(), in.readInt())); } }
			try (var in = new DataInputStream(new BufferedInputStream(Files.newInputStream(Path.of(stores.get(i) + ".ext"))))) { while (in.available() > 0) { byte[] k = in.readNBytes(in.readInt()); extra.put(k, in.readNBytes(in.readInt())); } }
		}
		rows.sort((a, b) -> Arrays.compareUnsigned(a.key, b.key)); for (int i = 1; i < rows.size(); i++) if (Arrays.equals(rows.get(i - 1).key, rows.get(i).key)) throw new IOException("chunk twice " + HexFormat.of().formatHex(rows.get(i).key));
		// Named entries stand between the chunks in the order of the database, so every table is cut there
		List<byte[]> ek = new ArrayList<>(extra.keySet()); int e = 0, number = 5; List<Table> all = new ArrayList<>(); Table t = null; int i = 0;
		while (i < rows.size() || e < ek.size()) {
			boolean ext = i >= rows.size() || e < ek.size() && Arrays.compareUnsigned(ek.get(e), rows.get(i).first) < 0; if (t == null) all.add(t = new Table(out, number++));
			if (ext) { TreeMap<byte[], byte[]> m = new TreeMap<>(ORDER); int size = 0; while (e < ek.size() && size < 60000 && (i >= rows.size() || Arrays.compareUnsigned(ek.get(e), rows.get(i).first) < 0)) { byte[] v = extra.get(ek.get(e)); m.put(ek.get(e++), v); size += v.length + 30; } t.add(m.firstKey(), m.lastKey(), finish(rows(m))); }
			else { Row r = rows.get(i++); ByteBuffer b = ByteBuffer.allocate(r.size); while (b.hasRemaining()) if (ch[r.file].read(b, r.at + b.position()) < 0) throw new EOFException(); t.add(r.first, r.last, b.array()); }
			if (t.at > 32L << 20) { t.close(); t = null; }
		}
		if (t != null) t.close(); Out v = new Out(); String cmp = "leveldb.BytewiseComparator"; v.var(1); v.var(cmp.length()); v.all(cmp.getBytes()); v.var(2); v.var(3); v.var(9); v.var(0); v.var(3); v.var(number + 1); v.var(4); v.var(10); for (Table q : all) { v.var(7); v.var(5); v.var(q.number); v.var(q.at); inner(v, q.first); inner(v, q.last); }
		Out m = new Out(); byte[] rec = v.toByteArray(); int at = 0; boolean begin = true; while (true) { int left = 32768 - m.size() % 32768; if (left < 7) { for (int k = 0; k < left; k++) m.write(0); left = 32768; } int n = Math.min(left - 7, rec.length - at); boolean end = at + n == rec.length; int type = begin ? end ? 1 : 2 : end ? 4 : 3; CRC32C c = new CRC32C(); c.update(type); c.update(rec, at, n); int w = (int) c.getValue(); w = (w >>> 15 | w << 17) + 0xa282ead8; m.i32(w); m.i16(n); m.write(type); m.write(rec, at, n); at += n; begin = false; if (end) break; }
		Files.write(out.resolve("MANIFEST-000002"), m.toByteArray()); Files.writeString(out.resolve("CURRENT"), "MANIFEST-000002\n"); Files.write(out.resolve("000003.log"), new byte[0]); System.out.println(rows.size() + " chunks, " + extra.size() + " named entries, " + all.size() + " tables");
	}
	// ---- the open sea ----
	static int hash(int x, int z, int s) { int h = x * 374761393 + z * 668265263 + s; h = (h ^ h >>> 13) * 1274126177; return h ^ h >>> 16; }
	static float soft(int x, int z, int size, int s) { int ix = Math.floorDiv(x, size), iz = Math.floorDiv(z, size); float u = (x - ix * size) / (float) size, v = (z - iz * size) / (float) size; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); float a = (hash(ix, iz, s) & 0xffff) / 65535F, b = (hash(ix + 1, iz, s) & 0xffff) / 65535F, c = (hash(ix, iz + 1, s) & 0xffff) / 65535F, d = (hash(ix + 1, iz + 1, s) & 0xffff) / 65535F; return ((a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v) * 2 - 1; }
	static final class Drawing {
		int n, step, from; short[] h; byte[] kind, wild, full; List<String> kinds = new ArrayList<>();
		Drawing(Path f) throws IOException { try (var in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(Files.newInputStream(f)), 1 << 20))) { n = in.readShort(); step = in.readShort(); from = in.readShort(); int k = in.readShort(); for (int i = 0; i < k; i++) kinds.add("minecraft:" + new String(in.readNBytes(in.readShort()))); h = new short[n * n]; for (int i = 0; i < n * n; i++) h[i] = in.readShort(); kind = in.readNBytes(n * n); wild = in.readNBytes(n * n); full = in.readNBytes(n * n); } }
		float height(int x, int z) { float fx = Math.clamp((x - from) / (float) step, 0F, n - 1.001F), fz = Math.clamp((z - from) / (float) step, 0F, n - 1.001F); int ix = (int) fx, iz = (int) fz, i = iz * n + ix; fx -= ix; fz -= iz; return ((h[i] * (1 - fx) + h[i + 1] * fx) * (1 - fz) + (h[i + n] * (1 - fx) + h[i + n + 1] * fx) * fz) / 64F; }
		/** The same rule as WorldMaker.open: a square of 15 x 15 chunks (numbered from its middle) that holds nothing but deep sea. */
		boolean open(int sx, int sz) { int a = sx * 240 - 112 - 48, b = sz * 240 - 112 - 48; for (int x = a; x <= a + 240 + 96; x += 8) for (int z = b; z <= b + 240 + 96; z += 8) { int ix = Math.round((x - from) / (float) step), iz = Math.round((z - from) / (float) step); if (ix < 0 || iz < 0 || ix >= n || iz >= n) return false; int i = iz * n + ix; if ((full[i] & 255) != 255 || h[i] > 44 * 64) return false; } return true; }
	}
	static Done sea(Drawing d, int cx, int cz) {
		int[] top = new int[256], bio = new int[16]; int low = 99; for (int i = 0; i < 256; i++) { int x = cx * 16 + (i & 15), z = cz * 16 + (i >> 4); top[i] = Math.round(d.height(x, z) + soft(x, z, 48, 5) * 5 + soft(x, z, 17, 6) * 2.4F + soft(x, z, 7, 7) * .8F); low = Math.min(low, top[i]); }
		String b0 = null; int[] g = new int[256]; int gravel = of("minecraft:gravel")[0], sand = of("minecraft:sand")[0], dirt = of("minecraft:dirt")[0], stone = of("minecraft:stone")[0], deep = of("minecraft:deepslate[axis=y]")[0], bed = of("minecraft:bedrock")[0], grass = of("minecraft:seagrass")[0], kelp = of("minecraft:kelp[age=25]")[0], clay = of("minecraft:clay")[0];
		for (int i = 0; i < 16; i++) { int ix = Math.clamp(Math.round((cx * 16 + (i & 3) * 4 - d.from) / (float) d.step), 0, d.n - 1), iz = Math.clamp(Math.round((cz * 16 + (i >> 2) * 4 - d.from) / (float) d.step), 0, d.n - 1); b0 = d.kinds.get(d.kind[iz * d.n + ix]); bio[i] = BIOME.get(b0); }
		boolean warm = b0.contains("warm") || b0.contains("river"), ice = b0.contains("frozen"); int[] tall = new int[256]; for (int i = 0; i < 256; i++) { int x = cx * 16 + (i & 15), z = cz * 16 + (i >> 4); float q = soft(x, z, 40, 9), k = soft(x, z, 60, 11); g[i] = warm ? sand : q > .35F ? sand : q < -.72F ? clay : gravel; int r = hash(x, z, 77) & 1023; if (!ice && k > .25F && r < 90 && !b0.equals("minecraft:warm_ocean")) tall[i] = Math.min(60 - top[i], 6 + (hash(x, z, 78) & 15)); else if (!ice && r > 900) tall[i] = -1; }
		TreeMap<byte[], byte[]> t = new TreeMap<>(ORDER);
		for (int s = -4; s <= 3; s++) { int[] a = new int[4096], b = null; boolean plants = false; for (int i = 0; i < 256; i++) for (int k = 0; k < 16; k++) { int y = s * 16 + k, x = i & 15, z = i >> 4, q = x << 8 | z << 4 | k, v; if (y == -64 || y < -59 && (hash(cx * 16 + x, cz * 16 + z, y) & 7) > y + 64) v = bed; else if (y < top[i] - 3) v = y < (hash(cx * 16 + x, cz * 16 + z, 3) & 7) ? deep : stone; else if (y < top[i]) v = g[i]; else if (y > 62) v = AIR; else if (tall[i] > 0 && y < top[i] + tall[i]) { v = kelp; plants = true; } else if (tall[i] < 0 && y == top[i]) { v = grass; plants = true; } else v = WATER; a[q] = v; }
			if (plants) { b = new int[4096]; Arrays.fill(b, AIR); for (int i = 0; i < 4096; i++) if (a[i] == kelp || a[i] == grass) b[i] = WATER; } t.put(key(cx, cz, 0x2f, s), section(s, a, b)); }
		int[] h = new int[256]; Arrays.fill(h, 127); int[][] bb = new int[24][]; int[] one = new int[64]; for (int i = 0; i < 64; i++) one[i] = bio[i & 15]; bb[0] = one; t.put(key(cx, cz, 0x2b), data3d(h, bb)); t.put(key(cx, cz, 0x2c), new byte[]{0x2a}); t.put(key(cx, cz, 0x36), new byte[]{2, 0, 0, 0}); t.put(key(cx, cz, 0x41), new byte[]{0}); return done(t, List.of());
	}
	static boolean inside(int x, int z) { return Math.max(Math.hypot(x, z) * 0.92, Math.max(Math.abs(x), Math.abs(z))) < 22400; }
	static boolean square(int c, int r) { return inside(Math.max(0, Math.abs(c * 240) - 120), Math.max(0, Math.abs(r * 240) - 120)); }

	public static void main(String[] a) throws Exception {
		int cores = Integer.getInteger("cpus", 6); var pool = Executors.newFixedThreadPool(cores, r -> { Thread t = new Thread(r); t.setDaemon(true); return t; });
		if (a[0].equals("states")) {
			Set<String> all = ConcurrentHashMap.newKeySet(); List<Future<?>> f = new ArrayList<>(); for (Path p : Files.list(Path.of(a[1])).toList()) f.add(pool.submit(() -> { for (var c : region(p)) if ("minecraft:full".equals(c.get("status"))) for (Object s : list(c.get("sections"))) { var m = map(s); if (m.get("block_states") != null) for (Object q : list(map(m.get("block_states")).get("palette"))) all.add(state(q)); if (m.get("biomes") != null) for (Object q : list(map(m.get("biomes")).get("palette"))) all.add("biome " + plain(q)); for (Object q : list(c.get("block_entities"))) { var b = map(q); all.add("box " + b.get("id") + " " + b.get("LootTable")); } } return null; })); for (var q : f) q.get(); Files.write(Path.of(a[2]), new TreeSet<>(all)); System.out.println(all.size() + " states");
		} else if (a[0].equals("chunks")) { // REGIONFOLDER ENTITYFOLDER TABLE STOREFOLDER MAP NUMBER FIRST LAST (rows of squares): one store for each region file
			Path in = Path.of(a[1]), ent = Path.of(a[2]), store = Path.of(a[4]); table(Path.of(a[3])); pots(Path.of(a[3] + ".pots")); Files.createDirectories(store); Drawing d = new Drawing(Path.of(a[5])); Box box = new Box(); box.start = Integer.parseInt(a[6]); AtomicInteger n = new AtomicInteger(), skip = new AtomicInteger(); List<Future<?>> f = new ArrayList<>(); ConcurrentHashMap<Long, Boolean> open = new ConcurrentHashMap<>(); int low = Integer.parseInt(a[7]), high = Integer.parseInt(a[8]);
			for (Path p : Files.list(in).toList()) { String nm = p.getFileName().toString().replace("r.", "").replace(".mca", ""); f.add(pool.submit(() -> {
				Map<Long, List<Object>> mobs = new HashMap<>(); for (var e : region(ent.resolve(p.getFileName()))) { int[] q = (int[]) (e.containsKey("Position") ? e.get("Position") : e.get("pos")); mobs.put((long) q[0] << 32 | q[1] & 0xffffffffL, list(e.containsKey("Entities") ? e.get("Entities") : e.get("entities"))); }
				List<Done> all = new ArrayList<>(); for (var c : region(p)) { int x = num(c.get("xPos")), z = num(c.get("zPos")), sx = Math.floorDiv(x + 7, 15), sz = Math.floorDiv(z + 7, 15); if (sz < low || sz > high || !square(sx, sz) || open.computeIfAbsent((long) sx << 32 | sz & 0xffffffffL, k -> d.open(sx, sz))) continue; if (!"minecraft:full".equals(c.get("status"))) { skip.incrementAndGet(); continue; } all.add(chunk(c, mobs.get((long) x << 32 | z & 0xffffffffL), box)); n.incrementAndGet(); }
				if (!all.isEmpty()) save(store.resolve("b" + low + "_" + nm), all); return null; })); } for (var q : f) q.get(); System.out.println(n + " chunks, unfinished " + skip + ", creatures " + Box.COUNT); MISSING.forEach((k, v) -> System.out.println("MISSING " + k + " " + v)); box.odd.forEach((k, v) -> System.out.println("ODD " + k + " " + v));
		} else if (a[0].equals("sea")) { // MAP TABLE STOREFOLDER FIRST LAST row of squares
			Drawing d = new Drawing(Path.of(a[1])); table(Path.of(a[2])); Path store = Path.of(a[3]); Files.createDirectories(store); int r0 = Integer.parseInt(a[4]), r1 = Integer.parseInt(a[5]); AtomicInteger n = new AtomicInteger(); List<Future<?>> f = new ArrayList<>(); for (int r = r0; r <= r1; r++) { int z = r; f.add(pool.submit(() -> { List<Done> all = new ArrayList<>(); for (int c = -95; c <= 95; c++) if (square(c, z) && d.open(c, z)) for (int i = 0; i < 225; i++) all.add(sea(d, c * 15 - 7 + i % 15, z * 15 - 7 + i / 15)); if (!all.isEmpty()) save(store.resolve("sea" + z), all); n.addAndGet(all.size()); return null; })); } for (var q : f) q.get(); System.out.println(n + " chunks of open sea");
		} else if (a[0].equals("db")) { List<Path> s = new ArrayList<>(); for (Path p : Files.list(Path.of(a[1])).sorted().toList()) if (p.toString().endsWith(".idx")) s.add(Path.of(p.toString().replace(".idx", ""))); db(s, Path.of(a[2])); }
		pool.shutdown();
	}
	static void pots(Path f) throws IOException { for (String l : Files.readAllLines(f)) { String[] p = l.split("\t"); if (p[0].equals("L")) Box.LOOT.put(p[1], p[2]); else Box.POT.put(p[0], HexFormat.of().parseHex(p[1])); } }
}
