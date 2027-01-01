package dbcport.client;

import dbcport.ActionPayload;
import dbcport.Fighter;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/** Free Battle: pick any fighter, as in the games. Those who teach an attack have a star. */
public class FreeScreen extends Screen {
	private static final String[] HARD = {"Easy", "Normal", "Hard", "Extreme"}; private static final int ROWS = 8, PAGE = ROWS * 3;
	private static int page, hard = 1; private static String search = "";
	private final List<Button> list = new ArrayList<>(); private int pages;
	public FreeScreen() { super(Component.translatable("dbcport.free")); }
	@Override public boolean isPauseScreen() { return false; }
	private int left() { return width / 2 - 160; }
	private int top() { return Math.max(4, height / 2 - 112); }
	private Button button(String t, int x, int y, int w, Runnable r) { return addRenderableWidget(Button.builder(Component.literal(t), b -> r.run()).bounds(x, y, w, 18).build()); }
	@Override protected void init() {
		int l = left(), t = top(); EditBox box = addRenderableWidget(new EditBox(font, l + 1, t + 19, 200, 16, Component.literal("Search"))); box.setHint(Component.literal("Search a name...")); box.setValue(search); box.setResponder(v -> { if (!v.equals(search)) { search = v; page = 0; fill(); } });
		button("Fight: " + HARD[hard], l + 206, t + 18, 114, () -> { hard = (hard + 1) % HARD.length; rebuildWidgets(); });
		button("<", l, t + 202, 40, () -> { page = (page + pages - 1) % pages; fill(); }); button(">", l + 280, t + 202, 40, () -> { page = (page + 1) % pages; fill(); }); fill();
	}
	private void fill() {
		list.forEach(this::removeWidget); list.clear(); List<String> all = List.copyOf(Fighter.SUPERS.keySet()); List<Integer> show = new ArrayList<>(); Set<String> seen = new HashSet<>();
		for (int i = 0; i < all.size(); i++) { String n = name(all.get(i)); if (n.toLowerCase(Locale.ROOT).contains(search.toLowerCase(Locale.ROOT).trim()) && seen.add(n + moves(all.get(i)))) show.add(i); }
		pages = Math.max(1, (show.size() + PAGE - 1) / PAGE); page = Math.min(page, pages - 1);
		for (int k = 0; k < PAGE && page * PAGE + k < show.size(); k++) { int i = show.get(page * PAGE + k); String kind = all.get(i); List<Integer> t = Fighter.TEACHES.get(kind); Button b = button((t != null ? "* " : "") + brief(name(kind)), left() + k % 3 * 107, top() + 40 + k / 3 * 20, 105, () -> { DbcPortClient.send(ActionPayload.FREE, i | hard << 10); minecraft.gui.setScreen(null); });
			b.setTooltip(Tooltip.create(Component.literal(name(kind) + "\n" + moves(kind) + (t == null ? "" : "\nTeaches: " + String.join(", ", t.stream().map(x -> dbcport.Tech.FILM.get(x - dbcport.Tech.MORE).name()).toList()))))); list.add(b); }
	}
	/** Fits a button; the whole name is in the tooltip. */
	private static String brief(String n) { return n.replace("Super Saiyan ", "SSJ").replace("Super Saiyan", "SSJ").replace("SSJGod", "God").replace("Ultra Instinct", "UI").replace("Half-Corrupted", "Half").replace("Red Ribbon Soldier", "RR Soldier").replace("Staff Officer", "Officer").replace("Great Ape", "Ape").replace("Giant Orange", "Giant").replace("Super Majin Buu", "Super Buu").replace("Mercenary ", "").replace(" (SSJ)", " SSJ"); }
	private static String name(String kind) { return Component.translatable("dbcport.npc." + kind).getString(); }
	private static String moves(String kind) { return String.join(", ", Fighter.SUPERS.get(kind).stream().map(Fighter.Super::name).toList()); }
	@Override public void extractBackground(GuiGraphicsExtractor g) { super.extractBackground(g); int l = left() - 6, t = top() - 4; g.fill(l, t, l + 332, t + 230, 0xE0101828); g.fill(l, t, l + 332, t + 16, 0xFFE07A1F); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) { super.extractRenderState(g); g.centeredText(font, title, width / 2, top(), -1); g.centeredText(font, "Page " + (page + 1) + "/" + pages + "   * teaches an attack", width / 2, top() + 207, 0xFFFFD84A); }
}
