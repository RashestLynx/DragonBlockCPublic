package dbcport.client;

import dbcport.PlayerData;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.social.EntityPortraitWidget;
import net.minecraft.network.chat.Component;

/** Body and face: a man's or a woman's body, skin, nose, mouth, eyes. Opened from the character page. */
public class LookScreen extends Screen {
	private static final String[] FIGURES = {"My own skin", "Man", "Woman"};
	private static final String[] ROWS = {"automatic", "close", "apart, lower", "close, lower", "apart, higher", "close, higher", "off", "far apart"};
	private final CharacterScreen back;
	public LookScreen(CharacterScreen back) { super(Component.literal("Body and face")); this.back = back; }
	@Override public boolean isPauseScreen() { return false; }
	private void show(int look) { PlayerData d = back.with(look); Looks.preview = d; }
	private void change(int look) { show(look); rebuildWidgets(); }
	@Override protected void init() {
		int l = width / 2 - 40, t = height / 2 - 80, r = back.race(), look = back.look(), f = RaceSkin.figure(r, look), y = t + 24; if (Looks.preview == null) { PlayerData d = back.with(look); Looks.preview = d; }
		if (r < 3 || r == dbcport.Formulas.MAJIN) { addRenderableWidget(Button.builder(Component.literal("Body: " + FIGURES[f]), b -> change(RaceSkin.nextFigure(r, look))).bounds(l, y, 180, 18).build()); y += 20; }
		if (f == 0) addRenderableWidget(Button.builder(Component.literal("Eyes in the forms: " + ROWS[RaceSkin.eyeRow(look)]), b -> change(RaceSkin.nextEyeRow(look))).bounds(l, y, 180, 18).build());
		if (f > 0) for (int i = 0; i < 6; i++) { int part = i; if (RaceSkin.count(r, i) < 2) continue; addRenderableWidget(Button.builder(Component.literal(RaceSkin.PARTS[i] + ": " + (RaceSkin.get(r, look, i) + 1)), b -> change(RaceSkin.next(r, look, part))).bounds(l, y, 180, 16).build()); y += 17; }
		addRenderableWidget(Button.builder(Component.translatable("gui.done"), b -> onClose()).bounds(l, t + 152, 180, 18).build());
	}
	@Override public void onClose() { Looks.preview = null; minecraft.gui.setScreen(back); }
	@Override public void removed() { Looks.preview = null; super.removed(); }
	@Override public void extractBackground(GuiGraphicsExtractor g) { super.extractBackground(g); int l = width / 2 - 155, t = height / 2 - 85; g.fill(l, t, l + 310, t + 180, 0xE0101828); g.fill(l, t, l + 310, t + 16, 0xFFE07A1F); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) {
		super.extractRenderState(g); int l = width / 2 - 150, t = height / 2 - 80; g.centeredText(font, title, width / 2, t - 1, -1);
		EntityPortraitWidget.extractEntityInInventoryFollowsMouse(g, l, t + 20, l + 100, t + 170, 60F, 0.0625F, 0.004F, minecraft.getEntityRenderDispatcher().extractEntity(minecraft.player, 1F));
	}
}
