package dbcport.client;

import dbcport.DbcPort;
import dbcport.PlayerData;
import dbcport.Tech;
import java.util.List;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/** The controller's menu: everything that has a key of its own on the keyboard (page 0), the attack buttons and settings (1), and the list of buttons (2). */
public class PadScreen extends Screen {
	private final int page;
	public PadScreen(int page) { super(Component.literal(page == 0 ? "Dragon Block C" : page == 1 ? "Controller settings" : "Controller buttons")); this.page = page; }
	@Override public boolean isPauseScreen() { return false; }
	private int left() { return width / 2 - 160; }
	private int top() { return Math.max(4, height / 2 - 112); }
	private void button(String t, int x, int y, int w, Runnable r) { addRenderableWidget(Button.builder(Component.literal(t), b -> r.run()).bounds(x, y, w, 20).build()); }
	private void show(Screen s) { minecraft.gui.setScreen(s); }
	private void press(KeyMapping k) { show(null); var a = (dbcport.client.mixin.KeyMappingAccessor) k; a.dbcport$clicks(a.dbcport$clicks() + 1); }
	private void change(Runnable r) { r.run(); PadOptions.save(); rebuildWidgets(); }
	private int n; private void cell(String t, Runnable r) { button(t, left() + n % 3 * 108, top() + 26 + n / 3 * 24, 104, r); n++; }
	@Override protected void init() {
		int l = left(), t = top(); n = 0; PlayerData d = DbcPort.get(minecraft.player);
		if (page == 0) {
			cell("Character", () -> show(new CharacterScreen())); cell("Story", () -> show(new StoryScreen())); cell("Attacks & skills", () -> show(new SkillScreen()));
			cell("Free Battle", () -> show(new FreeScreen())); cell("Places and worlds", () -> show(new PlacesScreen())); cell("Group", () -> show(new GroupScreen()));
			cell("Inventory", () -> press(minecraft.options.keyInventory)); cell("Chat", () -> press(minecraft.options.keyChat)); cell("Commands", () -> press(minecraft.options.keyCommand));
			cell("Fly / land", () -> press(DbcPortClient.FLY)); cell("Change view", () -> press(minecraft.options.keyTogglePerspective)); cell("Swap hands", () -> press(minecraft.options.keySwapOffhand));
			cell("Transform path", () -> press(DbcPortClient.PATH)); cell("Fuse", () -> press(DbcPortClient.FUSE)); cell("Ki blade", () -> press(DbcPortClient.WEAPON));
			cell("Advancements", () -> press(minecraft.options.keyAdvancements)); cell("Buttons", () -> show(new PadScreen(2))); cell("Settings", () -> show(new PadScreen(1)));
			n++; cell("Training", () -> show(new TrainingScreen())); cell("Cheats", () -> show(new CheatScreen()));
			return;
		}
		if (page == 1) {
			List<Integer> order = d.created() ? Pad.order(d) : List.of();
			for (int i = 0; i < 8; i++) { int k = i, now = i < order.size() ? order.get(i) : -1; Tech q = now < 0 ? null : Tech.of(d, now); button(Pad.name(i % 4) + "  " + (q == null ? "-" : q.name()), l + i / 4 * 162, t + 38 + i % 4 * 22, 158, () -> change(() -> next(d, order, k))); }
			button("Camera speed: " + Math.round(PadOptions.speed * 100) + "%", l, t + 136, 158, () -> change(() -> PadOptions.speed = PadOptions.speed >= 2 ? 0.5 : PadOptions.speed + 0.25)); button("Up and down: " + (PadOptions.invert ? "swapped" : "normal"), l + 162, t + 136, 158, () -> change(() -> PadOptions.invert ^= true));
			button("Vibration: " + (PadOptions.rumble ? "on" : "off"), l, t + 158, 158, () -> change(() -> PadOptions.rumble ^= true)); button("Hints: " + (!PadOptions.hints ? "off" : PadOptions.more ? "all" : "on"), l + 162, t + 158, 158, () -> change(() -> { if (!PadOptions.hints) PadOptions.hints = true; else if (!PadOptions.more) PadOptions.more = true; else PadOptions.hints = PadOptions.more = false; }));
			button("Button names: " + new String[] {"automatic", "Xbox", "PlayStation", "Switch"}[PadOptions.names], l, t + 180, 158, () -> change(() -> PadOptions.names = (PadOptions.names + 1) % 4)); button("Back", l + 162, t + 180, 158, () -> show(new PadScreen(0))); return;
		}
		button("Back", l + 108, t + 202, 104, () -> show(new PadScreen(0)));
	}
	/** The next owned attack for a button. An attack that lies on another button trades places. */
	private static void next(PlayerData d, List<Integer> order, int k) {
		List<Integer> all = Pad.owned(d); if (all.isEmpty() || k >= order.size()) return; int was = order.get(k), to = all.get((all.indexOf(was) + 1) % all.size());
		for (int i = 0; i < 8; i++) PadOptions.slots[i] = i < order.size() ? order.get(i) : -1; for (int i = 0; i < 8; i++) if (PadOptions.slots[i] == to) PadOptions.slots[i] = was; PadOptions.slots[k] = to;
	}
	@Override public boolean keyPressed(net.minecraft.client.input.KeyEvent e) { if (page > 0 && e.key() == com.mojang.blaze3d.platform.InputConstants.KEY_ESCAPE) { show(new PadScreen(0)); return true; } return super.keyPressed(e); }
	@Override public void extractBackground(GuiGraphicsExtractor g) { super.extractBackground(g); int l = left() - 6, t = top() - 4; g.fill(l, t, l + 332, t + 230, 0xE0101828); g.fill(l, t, l + 332, t + 16, 0xFFE07A1F); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) {
		super.extractRenderState(g); int l = left(), t = top(); g.centeredText(font, title, width / 2, t, -1);
		if (page == 1) { g.text(font, "Super Attacks: hold " + Pad.name(Pad.RT), l, t + 24, 0xFFFFD84A); g.text(font, "Ultimate: hold " + Pad.name(Pad.LT) + " + " + Pad.name(Pad.RT), l + 162, t + 24, 0xFFFFD84A); }
		if (page != 2) return;
		int[] b = {Pad.SOUTH, Pad.WEST, Pad.EAST, Pad.NORTH, Pad.RB, Pad.LB, Pad.LS, Pad.RS, Pad.UP, Pad.DOWN}; String[] w = {"Jump, rise. Twice: fly", "Punch, dig (hold)", "Ki blast", "Use, place, talk", "Boost (or power + stick)", "Guard. With stick: dodge", "Meditate. In flight: sink", "Lock on", "Inventory", "Drop the item"};
		for (int i = 0; i < b.length; i++) line(g, l, t + 22 + i * 13, b[i], w[i]);
		line(g, l, t + 152, Pad.CROSS, "Left, right: choose the item");
		String lt = Pad.name(Pad.LT); g.text(font, "Hold " + lt + ": power", l + 166, t + 22, 0xFFFFD84A); int[] c = {Pad.NORTH, Pad.WEST, Pad.SOUTH, Pad.EAST, Pad.RB, Pad.LB}; String[] v = {"Transform (hold)", "Kaioken (hold)", "Power down", "Instant Transm.", "Charge Ki (hold)", "Lower Ki (hold)"};
		for (int i = 0; i < c.length; i++) line(g, l + 166, t + 35 + i * 13, c[i], v[i]);
		g.text(font, "Hold " + Pad.name(Pad.RT) + ": Super Attacks", l + 166, t + 119, 0xFFFFD84A); g.text(font, "Hold a button to charge,", l + 166, t + 131, -1); g.text(font, "let go to fire.", l + 166, t + 141, -1); g.text(font, "Hold " + lt + " + " + Pad.name(Pad.RT) + ": Ultimate", l + 166, t + 155, 0xFFFFD84A);
		g.text(font, Pad.name(Pad.BACK) + ": this menu     " + Pad.name(Pad.START) + ": pause", l, t + 174, -1); g.text(font, "Text: click a text field, or press " + Pad.name(Pad.LS) + " in a menu.", l, t + 187, 0xFFB0B8C8);
	}
	private void line(GuiGraphicsExtractor g, int x, int y, int b, String t) { Pad.icon(g, b, x, y - 2, 12); g.text(font, t, x + 22, y, -1); }
}
