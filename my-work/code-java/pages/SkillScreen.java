package dbcport.client;

import dbcport.ActionPayload;
import dbcport.DbcPort;
import dbcport.PlayerData;
import dbcport.Skills;
import dbcport.Tech;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/** Everything learned: pick the Ki attack for the attack key, switch skills that cost Ki on or off, and make attacks of your own. */
public class SkillScreen extends Screen {
	private static final int[] SWITCHES = {Skills.DASH, Skills.KI_PROTECTION, Skills.KI_FIST, Skills.KI_INFUSE};
	private PlayerData shown; private static int page; private int slot = -1, type, speed = 1, damage = 50, effect, color = 2;
	public SkillScreen() { super(Component.translatable("dbcport.skills")); }
	@Override public boolean isPauseScreen() { return false; }
	private int left() { return width / 2 - 160; }
	private int top() { return Math.max(4, height / 2 - 112); }
	private Button button(String t, int x, int y, int w, Runnable r) { return addRenderableWidget(Button.builder(Component.literal(t), b -> r.run()).bounds(x, y, w, 18).tooltip(font.width(t) > w - 6 ? net.minecraft.client.gui.components.Tooltip.create(Component.literal(t)) : null).build()); }
	private void step(Runnable r) { r.run(); rebuildWidgets(); }
	@Override protected void init() {
		shown = DbcPort.get(minecraft.player); if (!shown.created()) return; int l = left(), t = top() + 28, n = 0;
		if (slot >= 0) {
			button("Type: " + Tech.TYPES[type], l, t, 158, () -> step(() -> { type = (type + 1) % 9; if (type == 7) type = 8; })); button("Speed: " + Tech.SPEEDS[speed], l + 162, t, 158, () -> step(() -> speed = (speed + 1) % 4));
			button("Damage: " + damage + "%  -", l, t + 22, 78, () -> step(() -> damage = Math.max(5, damage - 5))); button("+", l + 80, t + 22, 78, () -> step(() -> damage = Math.min(100, damage + 5)));
			button(effect > 0 ? "Explodes: Yes" : "Explodes: No", l + 162, t + 22, 158, () -> step(() -> effect ^= 1)); button("Colour: " + Tech.COLOR_NAMES[color], l, t + 44, 158, () -> step(() -> color = (color + 1) % Tech.COLORS.length));
			int code = Tech.encode(type, speed, damage, effect, color) & 0xFFFF; Tech x = Tech.decode(code, slot); button("Create (" + x.price() + " TP)", l + 162, t + 44, 158, () -> { DbcPortClient.send(ActionPayload.OWN, code | slot << 28); slot = -1; rebuildWidgets(); }).active = shown.tp >= x.price();
			button("Back", l + 110, t + 80, 100, () -> step(() -> slot = -1)); return;
		}
		java.util.List<Integer> own = java.util.stream.IntStream.range(0, Tech.COUNT).filter(i -> i != Tech.KI_BLAST && Tech.owns(shown, i)).boxed().toList(); int pages = Math.max(1, (own.size() + 13) / 14); page %= pages;
		for (int i = page * 14; i < Math.min(own.size(), page * 14 + 14); i++) { int k = own.get(i); button((shown.tech == k ? "> " : "") + Tech.of(shown, k).name(), l + n % 2 * 80, t + n / 2 * 19, 78, () -> DbcPortClient.send(ActionPayload.TECH, k)); n++; }
		if (pages > 1) button("More attacks (" + (page + 1) + "/" + pages + ")", l, t + 133, 158, () -> step(() -> page++));
		for (int i = 0; i < Tech.SLOTS; i++) { int k = i; button((shown.custom[i] == 0 ? "New " : "Redo ") + (i + 1), l + i * 40, top() + 190, 38, () -> step(() -> slot = k)); }
		for (int i = 0; i < SWITCHES.length; i++) { int s = SWITCHES[i]; if (shown.skill(s) > 0) button(Skills.NAMES[s] + (shown.off(s) ? ": off" : ": on"), l + 166 + i % 2 * 60, top() + 188 + i / 2 * 19, i % 2 == 0 ? 58 : 94, () -> DbcPortClient.send(ActionPayload.TOGGLE, s)); }
	}
	@Override public void tick() { super.tick(); if (DbcPort.get(minecraft.player) != shown) rebuildWidgets(); }
	@Override public void extractBackground(GuiGraphicsExtractor g) { super.extractBackground(g); int l = left() - 6, t = top() - 4; g.fill(l, t, l + 332, t + 232, 0xE0101828); g.fill(l, t, l + 332, t + 16, 0xFFE07A1F); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) {
		super.extractRenderState(g); int l = left(), t = top(); g.centeredText(font, title, width / 2, t, -1);
		if (slot >= 0) { g.text(font, "Your own Ki attack, slot " + (slot + 1), l, t + 16, 0xFFFFD84A); return; }
		g.text(font, "Ki attack on " + DbcPortClient.WAVE.getTranslatedKeyMessage().getString(), l, t + 16, 0xFFFFD84A); g.text(font, "Your own attacks", l, top() + 179, 0xFFFFD84A); g.text(font, "Skills", l + 166, t + 16, 0xFFFFD84A); int y = t + 28, n = 0, all = 0; for (int i = 0; i < Skills.COUNT; i++) if (shown.skill(i) > 0) all++;
		for (int i = 0; i < Skills.COUNT; i++) if (shown.skill(i) > 0) { g.text(font, Skills.NAMES[i] + " " + shown.skill(i), l + 166, y, -1); y += all > 17 ? 8 : 9; n++; }
		if (n < 3) g.textWithWordWrap(font, Component.literal("Masters teach more. Story > Places and worlds shows where to find them."), l + 166, y + 4, 154, 0xFF9FB4D0);
	}
}
