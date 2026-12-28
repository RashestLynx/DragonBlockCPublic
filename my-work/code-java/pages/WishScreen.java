package dbcport.client;

import dbcport.ActionPayload;
import dbcport.DragonBalls;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

public class WishScreen extends Screen {
	private int color = 1, left; private final java.util.List<DragonBalls.Wish> wishes;
	public WishScreen(boolean porunga) { super(Component.literal(porunga ? "Three wishes" : "Make your wish")); left = porunga ? 3 : 1; wishes = porunga ? DragonBalls.PORUNGA : DragonBalls.SHENRON; }
	@Override public boolean isPauseScreen() { return false; }
	@Override protected void init() {
		int x = width / 2 - 154, y = height / 2 - 78;
		for (int i = 0; i < wishes.size(); i++) {
			int w = i, cx = x + i % 2 * 156, cy = y + i / 2 * 23; boolean ki = wishes.get(i).special() == DragonBalls.KI_COLOR;
			addRenderableWidget(Button.builder(Component.literal(wishes.get(i).name()), b -> { DbcPortClient.send(ActionPayload.WISH, w | (ki ? color << 8 : 0)); if (--left < 1) minecraft.gui.setScreen(null); }).bounds(cx, cy, 152, 20).build());
			if (ki) addRenderableWidget(Button.builder(Component.literal(DragonBalls.KI_NAMES[color]), b -> { color = (color + 1) % DragonBalls.KI_NAMES.length; rebuildWidgets(); }).bounds(x + (i + 1) % 2 * 156, y + (i + 1) / 2 * 23, 80, 20).build());
		}
	}
	@Override public void tick() { super.tick(); if (minecraft.level.getEntitiesOfClass(dbcport.Fighter.class, minecraft.player.getBoundingBox().inflate(40), f -> f.mode() == dbcport.Fighter.DRAGON).isEmpty()) onClose(); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) { super.extractRenderState(g); g.centeredText(font, title, width / 2, height / 2 - 96, 0xFFFFD84A); }
}
