package dbcport.client;

import dbcport.ActionPayload;
import dbcport.DbcPort;
import dbcport.Forms;
import dbcport.Formulas;
import dbcport.PlayerData;
import dbcport.Story;
import java.util.List;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/** Every transformation of the race in one list (the user's wish). Transform goes straight to the one picked here; "Step by step" follows a way from form to form as before. */
public class FormScreen extends Screen {
	private PlayerData shown;
	public FormScreen() { super(Component.literal("Transformations (grey: not learned yet)")); }
	@Override public boolean isPauseScreen() { return false; }
	private int left() { return width / 2 - 160; }
	private int top() { return Math.max(4, height / 2 - 116); }
	private static String brief(String n) { return n.replace("Legendary Super Saiyan (Full Power)", "Legendary Full Power").replace("Legendary Super Saiyan", "Legendary SSJ").replace("Mastered Ultra Instinct", "Mastered UI").replace("Ultra Instinct", "UI").replace("Super Saiyan ", "SSJ ").replace("Super Saiyan", "SSJ"); }
	@Override protected void init() {
		shown = DbcPort.get(minecraft.player); if (!shown.created()) return; int l = left(), t = top(), n = 0, align = Story.get(minecraft.player).align;
		for (int g : Forms.all(shown.race)) {
			boolean may = Forms.mayChoose(shown, align, g); String name = Forms.goalName(shown.race, g);
			Button b = addRenderableWidget(Button.builder(Component.literal((shown.goal == g ? "> " : "") + brief(name)), x -> DbcPortClient.send(ActionPayload.FORM, g)).bounds(l + n % 3 * 107, t + 20 + n / 3 * 20, 105, 18).build()); n++;
			b.active = may; b.setTooltip(Tooltip.create(Component.literal(may ? Formulas.saiyan(shown.race) && g == Forms.goal(1, false) ? name + "\nTransform again: SSJ 2, SSJ 3, God, " + (align < 33 ? "Rosé" : "Blue") : name : name + "\nNeeds: " + Forms.asks(shown.race, g))));
		}
		addRenderableWidget(Button.builder(Component.literal((shown.goal == 0 ? "> " : "") + "Step by step: " + Formulas.pathName(shown.race, shown.path)), x -> DbcPortClient.send(shown.goal != 0 ? ActionPayload.FORM : ActionPayload.PATH, 0)).bounds(l, t + 186, 212, 18).build());
		addRenderableWidget(Button.builder(Component.literal("Back"), x -> minecraft.gui.setScreen(new PadScreen(0))).bounds(l + 214, t + 186, 105, 18).build());
	}
	@Override public void tick() { super.tick(); if (DbcPort.get(minecraft.player) != shown) rebuildWidgets(); }
	@Override public void extractBackground(GuiGraphicsExtractor g) { super.extractBackground(g); int l = left() - 6, t = top() - 4; g.fill(l, t, l + 332, t + 236, 0xE0101828); g.fill(l, t, l + 332, t + 16, 0xFFE07A1F); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) {
		super.extractRenderState(g); g.centeredText(font, title, width / 2, top(), -1); if (shown == null || !shown.created()) return;
		g.centeredText(font, "Pick one, then hold " + (Pad.connected() ? Pad.name(Pad.LT) + " + " + Pad.name(Pad.NORTH) : DbcPortClient.ASCEND.getTranslatedKeyMessage().getString()) + " to transform", width / 2, top() + 208, 0xFFFFD84A);
	}
}
