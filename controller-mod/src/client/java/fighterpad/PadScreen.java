package fighterpad;

import net.minecraft.client.KeyMapping;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/** Shortcuts and settings (first page), and the list of all buttons (second page). */
public class PadScreen extends Screen {
	private final boolean list; private int layer;
	public PadScreen(boolean list) { super(Component.literal(list ? "Controller buttons" : "Controller")); this.list = list; }
	@Override public boolean isPauseScreen() { return false; }
	private int left() { return width / 2 - 160; }
	private int top() { return Math.max(4, height / 2 - 100); }
	private void button(String t, int x, int y, int w, Runnable r) { addRenderableWidget(Button.builder(Component.literal(t), b -> r.run()).bounds(x, y, w, 20).build()); }
	private void press(KeyMapping k) { minecraft.gui.setScreen(null); var a = (fighterpad.mixin.KeyMappingAccessor) k; a.fighterpad$clicks(a.fighterpad$clicks() + 1); }
	private void change(Runnable r) { r.run(); PadOptions.save(); rebuildWidgets(); }
	@Override protected void init() {
		int l = left(), t = top(), r = l + 162;
		if (list) { for (int i = 0; i < 4; i++) { int k = i; if (i == 0 || i == 3 ? i == 0 || Binds.layer(1) && Binds.layer(2) : Binds.layer(i)) button(i == 0 ? "No trigger" : Binds.layerName(i), l + i * 81, t + 20, 78, () -> { layer = k; }); } button("Back", l + 108, t + 192, 104, () -> minecraft.gui.setScreen(new PadScreen(false))); return; }
		button("Inventory", l, t + 22, 104, () -> press(minecraft.options.keyInventory)); button("Chat", l + 108, t + 22, 104, () -> press(minecraft.options.keyChat)); button("Commands", l + 216, t + 22, 104, () -> press(minecraft.options.keyCommand));
		button("Change view", l, t + 46, 104, () -> press(minecraft.options.keyTogglePerspective)); button("Swap hands", l + 108, t + 46, 104, () -> press(minecraft.options.keySwapOffhand)); button("Advancements", l + 216, t + 46, 104, () -> press(minecraft.options.keyAdvancements));
		button("Camera speed: " + Math.round(PadOptions.speed * 100) + "%", l, t + 78, 158, () -> change(() -> PadOptions.speed = PadOptions.speed >= 2 ? 0.5 : PadOptions.speed + 0.25)); button("Up and down: " + (PadOptions.invert ? "swapped" : "normal"), r, t + 78, 158, () -> change(() -> PadOptions.invert ^= true));
		button("Vibration: " + (PadOptions.rumble ? "on" : "off"), l, t + 102, 158, () -> change(() -> PadOptions.rumble ^= true)); button("Trigger hints: " + (PadOptions.hints ? "on" : "off"), r, t + 102, 158, () -> change(() -> PadOptions.hints ^= true));
		button("Button names: " + new String[] {"automatic", "Xbox", "PlayStation", "Switch"}[PadOptions.names], l, t + 126, 158, () -> change(() -> PadOptions.names = (PadOptions.names + 1) % 4)); button("All buttons", r, t + 126, 158, () -> minecraft.gui.setScreen(new PadScreen(true)));
		button("Fighter layout", l, t + 158, 104, () -> Binds.preset("fighter")); button("Classic layout", l + 108, t + 158, 104, () -> Binds.preset("classic")); button("Reload binds", l + 216, t + 158, 104, Binds::again);
	}
	@Override public void extractBackground(GuiGraphicsExtractor g) { super.extractBackground(g); int l = left() - 6, t = top() - 4; g.fill(l, t, l + 332, t + 222, 0xE0101828); g.fill(l, t, l + 332, t + 16, 0xFFE07A1F); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) {
		super.extractRenderState(g); int l = left(), t = top(); g.centeredText(font, title, width / 2, t, -1);
		if (!list) { g.text(font, "Buttons are set in config/fighter-pad-binds.properties", l, t + 186, 0xFFB0B8C8); return; }
		int n = 0; for (int b = 0; b < Pad.COUNT; b++) { if (b == 5 || b > Pad.RIGHT && b < Pad.LT) continue; String a = Binds.of(layer, b); if (a.isEmpty() && n > 13) continue; int x = l + n / 8 * 162, y = t + 48 + n % 8 * 16; int in = n / 8 == 0 ? 34 : 62; String q = Binds.title(a); if (font.width(q) > 156 - in) q = font.plainSubstrByWidth(q, 150 - in) + "."; g.text(font, Pad.name(b), x, y, Pad.tint(b)); g.text(font, q, x + in, y, -1); n++; }
	}
}
