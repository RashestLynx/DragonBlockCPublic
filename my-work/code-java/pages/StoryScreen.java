package dbcport.client;

import dbcport.ActionPayload;
import dbcport.DbcPort;
import dbcport.Formulas;
import dbcport.PlayerData;
import dbcport.Story;
import dbcport.StoryData;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

public class StoryScreen extends Screen {
	private StoryData shown;
	public StoryScreen() { super(Component.translatable("dbcport.story")); }
	@Override public boolean isPauseScreen() { return false; }
	private StoryData data() { return Story.get(minecraft.player); }
	private static void act(int op, int arg) { DbcPortClient.send(ActionPayload.STORY, op | arg << 4); }
	private Button button(String t, int x, int y, int w, Runnable r) { return addRenderableWidget(Button.builder(Component.literal(t), b -> r.run()).bounds(x, y, w, 20).build()); }
	private int left() { return width / 2 - 160; }
	private int top() { return Math.max(4, height / 2 - 124); }

	@Override protected void init() {
		shown = data(); int l = left(), t = top(), n = Story.SAGAS.size(); Story.Mission m = shown.mission(); PlayerData c = DbcPort.get(minecraft.player);
		button("<", l, t + 16, 20, () -> act(Story.SAGA, (shown.saga + n - 1) % n)); button(">", l + 300, t + 16, 20, () -> act(Story.SAGA, (shown.saga + 1) % n));
		int y = t + 172;
		if (m != null && c.created()) {
			boolean skip = m.saiyan() && !Formulas.saiyan(c.race);
			if (skip) button("Skip (Saiyans only)", l + 60, y, 200, () -> act(Story.SKIP, 0));
			else if (m.steps().isEmpty()) button(away(m) ? m.at().equals("namek") ? "Go to Namek" : m.at().equals("earth") ? "Go to Earth" : "Go to the Time Chamber" : "Continue", l + 60, y, 200, () -> act(Story.NEXT, 0));
			else if (shown.done()) { button("For everyone", l, y, 104, () -> act(Story.NEXT, 0)); button("For myself", l + 108, y, 104, () -> act(Story.NEXT, 1)); button("For evil", l + 216, y, 104, () -> act(Story.NEXT, 2)); }
			else button(shown.active ? "Bring them back" : away(m) && m.at().equals("namek") ? "Start mission on Namek" : "Start mission", l + 60, y, 200, () -> { act(Story.START, 0); minecraft.gui.setScreen(null); });
		}
		button("Call Whis & Beerus", l, y + 21, 104, () -> { act(Story.CALL, 0); minecraft.gui.setScreen(null); });
		button(shown.original ? "Power: Original" : "Power: Matched", l + 108, y + 21, 104, () -> act(Story.STRENGTH, 0));
		button(minecraft.level.dimension() == Story.NULL_REALM ? "Go home" : "Null Realm", l + 216, y + 21, 104, () -> { act(Story.NULL, 0); minecraft.gui.setScreen(null); });
		button("Group", l, y + 42, 104, () -> minecraft.gui.setScreen(new GroupScreen())); button("Free Battle", l + 216, y + 42, 104, () -> minecraft.gui.setScreen(new FreeScreen())); button("Places and worlds", l + 108, y + 42, 104, () -> minecraft.gui.setScreen(new PlacesScreen()));
	}
	@Override public void tick() { super.tick(); if (data() != shown) rebuildWidgets(); }
	@Override public void extractBackground(GuiGraphicsExtractor g) { super.extractBackground(g); int l = left() - 6, t = top() - 4; g.fill(l, t, l + 332, t + 240, 0xE0101828); g.fill(l, t, l + 332, t + 16, 0xFFE07A1F); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) {
		super.extractRenderState(g); int l = left(), t = top(), y = 0xFFFFD84A; StoryData d = data(); Story.Saga s = Story.SAGAS.get(d.saga); Story.Mission m = d.mission();
		g.centeredText(font, title, width / 2, t, -1); g.centeredText(font, Component.translatable(s.title()), width / 2, t + 22, y);
		if (m == null) { g.centeredText(font, "This saga is finished.", width / 2, t + 70, -1); return; }
		g.text(font, Component.literal((d.at(d.saga) + 1) + "/" + s.missions().size() + "  ").append(Component.translatable(m.title())), l, t + 42, -1);
		int end = g.textWithWordWrap(font, Component.translatable(m.desc(), minecraft.player.getName()), l, t + 56, 318, 0xFFC8D0E0);
		var goals = lines(d); int v = Math.min(t + 160 - 9 * Math.max(3, goals.size()), end + 4);
		for (String line : goals) v = g.textWithWordWrap(font, Component.literal(line), l, v, 318, y);
		g.text(font, "Reward: " + m.tp() + " TP" + (m.items().isEmpty() ? "" : " + item") + (m.god() == 1 ? " + Super Saiyan God" : m.god() == 2 ? " + Super Saiyan Blue" : "") + (m.unlock() == dbcport.Forms.BEAST_KNOWN ? " + Beast" : m.unlock() == dbcport.Forms.ORANGE_KNOWN ? " + Orange" : "") + (m.techs().isEmpty() ? "" : m.techs().size() == 1 ? " + Ki attack" : " + " + m.techs().size() + " Ki attacks") + "    Good " + d.align + "%", l, t + 162, 0xFF8FE08F);
	}
	/** What is left to do, one line for each step. */
	static java.util.List<String> lines(StoryData d) {
		java.util.List<String> out = new java.util.ArrayList<>(); Story.Mission m = d.mission(); if (m == null) return out;
		String goal = Component.translatable(m.goal()).getString().replace('\n', ' ');
		for (int i = 0; i < m.steps().size() && i < 4; i++) {
			Story.Step s = m.steps().get(i); int need = d.need(i); String who = s.who() == null ? "" : Component.translatable("dbcport.npc." + s.who()).getString();
			String t = switch (s.t()) { case "kill" -> "Defeat " + who; case "form" -> "Transform: " + Formulas.formName(1, s.form()); case "talk" -> "Talk to " + who; case "item" -> "Carry cooked beef"; case "plains" -> "Go to a plains area"; case "null" -> "Go to the Null Realm"; default -> goal; };
			out.add("- " + t + (d.active ? "  " + d.count(i) + "/" + need : need > 1 && !s.t().equals("train") ? "  x" + need : ""));
		}
		return out;
	}
	private boolean away(Story.Mission m) { return m.at() != null && !minecraft.level.dimension().identifier().getPath().equals(m.at().equals("earth") ? "overworld" : m.at()); }
}
