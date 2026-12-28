package dbcport.client;

import dbcport.ActionPayload;
import dbcport.GearBlocks;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;

/** The gravity machine's page: how strong it pulls, and what it has left to burn. */
public class GravityScreen extends Screen {
	private static final int[] STEPS = {-100, -10, -1, 1, 10, 100};
	private final BlockPos at;
	public GravityScreen(BlockPos at) { super(Component.translatable("dbcport.machine")); this.at = at; }
	@Override public boolean isPauseScreen() { return false; }
	private GearBlocks.Machine machine() { return minecraft.level.getBlockEntity(at) instanceof GearBlocks.Machine m ? m : null; }
	@Override protected void init() {
		for (int i = 0; i < 6; i++) { int step = STEPS[i]; addRenderableWidget(Button.builder(Component.literal(step > 0 ? "+" + step : "" + step), b -> { var m = machine(); if (m != null) DbcPortClient.send(ActionPayload.GRAVITY, Math.clamp((int) m.gravity + (m.gravity == 1 && step > 1 ? step - 1 : step), 1, GearBlocks.MAX_GRAVITY)); }).bounds(width / 2 - 108 + i * 36, height / 2 - 2, 34, 20).build()); }
	}
	@Override public void tick() { super.tick(); if (machine() == null) onClose(); }
	@Override public void extractBackground(GuiGraphicsExtractor g) { super.extractBackground(g); int l = width / 2 - 116, t = height / 2 - 50; g.fill(l, t, l + 232, t + 104, 0xE0101828); g.fill(l, t, l + 232, t + 16, 0xFFE07A1F); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) {
		super.extractRenderState(g); var m = machine(); if (m == null) return; int x = width / 2, y = height / 2;
		g.centeredText(font, title, x, y - 46, -1); g.centeredText(font, "Gravity: " + (int) m.gravity + " x", x, y - 26, 0xFFFFD84A);
		g.centeredText(font, m.fuel.isEmpty() ? "No fuel. Use coal, wood or lava on the machine" : "Fuel: " + m.fuel.getCount() + " x " + m.fuel.getHoverName().getString(), x, y + 24, 0xFFC8D0E0);
		g.centeredText(font, m.burning > 0 && m.gravity > 1 ? "Running, " + m.burning / 20 + " s left on this piece" : "Not running", x, y + 38, m.burning > 0 ? 0xFF80FF90 : 0xFFFF9080);
	}
}
