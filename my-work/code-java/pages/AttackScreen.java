package dbcport.client;

import dbcport.DbcPort;
import dbcport.PlayerData;
import dbcport.Tech;
import java.util.List;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/** Which attack lies on one of the eight places of the controller: with sixty of them a list, not one after the other. */
public class AttackScreen extends Screen {
	private static final int PAGE = 27; private final int place; private int page;
	public AttackScreen(int place) { super(Component.literal((place < 4 ? "Super Attack: " : "Ultimate Attack: ") + Pad.name(place % 4))); this.place = place; }
	@Override public boolean isPauseScreen() { return false; }
	private int left() { return width / 2 - 160; }
	private int top() { return Math.max(4, height / 2 - 112); }
	@Override protected void init() {
		PlayerData d = DbcPort.get(minecraft.player); if (!d.created()) return; List<Integer> all = Pad.owned(d), order = Pad.order(d); int l = left(), t = top(), pages = Math.max(1, (all.size() + PAGE - 1) / PAGE), now = place < order.size() ? order.get(place) : -1; page %= pages;
		for (int i = page * PAGE, n = 0; i < Math.min(all.size(), page * PAGE + PAGE); i++, n++) {
			int k = all.get(i), at = order.indexOf(k); Tech q = Tech.of(d, k);
			addRenderableWidget(Button.builder(Component.literal((k == now ? "> " : "") + q.name()), b -> { PadScreen.put(order, place, k); minecraft.gui.setScreen(new PadScreen(1)); }).bounds(l + n % 3 * 107, t + 20 + n / 3 * 20, 105, 18).build())
				.setTooltip(Tooltip.create(Component.literal(q.name() + "\n" + Tech.TYPES[q.type()] + ", " + q.damage() + "% damage" + (at >= 0 && at < 8 && at != place ? "\nNow on " + (at < 4 ? "Super " : "Ultimate ") + Pad.name(at % 4) + ": they trade places" : ""))));
		}
		if (pages > 1) addRenderableWidget(Button.builder(Component.literal("More (" + (page + 1) + "/" + pages + ")"), b -> { page++; rebuildWidgets(); }).bounds(l, t + 204, 158, 18).build());
		addRenderableWidget(Button.builder(Component.literal("Back"), b -> minecraft.gui.setScreen(new PadScreen(1))).bounds(l + 162, t + 204, 158, 18).build());
	}
	@Override public void extractBackground(GuiGraphicsExtractor g) { super.extractBackground(g); int l = left() - 6, t = top() - 4; g.fill(l, t, l + 332, t + 230, 0xE0101828); g.fill(l, t, l + 332, t + 16, 0xFFE07A1F); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) { super.extractRenderState(g); g.centeredText(font, title, width / 2, top(), -1); }
}
