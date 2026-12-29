package dbcport.client;

import dbcport.ActionPayload;
import dbcport.DbcPort;
import dbcport.Formulas;
import dbcport.Gear;
import dbcport.GearBlocks;
import dbcport.PlayerData;
import dbcport.Training;
import dbcport.Worlds;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;

/** The gravity machine's page: how strong it pulls, what it runs on, and the exercises under it. */
public class GravityScreen extends Screen {
	private static final int[] STEPS = {-100, -10, -1, 1, 10, 100};
	private static final String[] TIPS = {"60 punches into the air. Your arms get heavy: the more it pulls, the slower they count", "Walk or run 120 blocks inside the room. No flying", "It fires ki at you. Punch 12 balls back when they are close; a hit takes one off"};
	private final Button[] train = new Button[3];
	private final BlockPos at;
	public GravityScreen(BlockPos at) { super(Component.translatable("dbcport.machine")); this.at = at; }
	@Override public boolean isPauseScreen() { return false; }
	private GearBlocks.Machine machine() { return minecraft.level.getBlockEntity(at) instanceof GearBlocks.Machine m ? m : null; }
	private int top() { return height / 2 - 92; }
	private Button button(String t, int x, int y, int w, Runnable r) { return addRenderableWidget(Button.builder(Component.literal(t), b -> r.run()).bounds(width / 2 + x, top() + y, w, 20).build()); }
	private void set(int g) { DbcPortClient.send(ActionPayload.GRAVITY, Math.clamp(g, 1, GearBlocks.MAX_GRAVITY)); }
	/** The pull that leaves half the strength: heavy, but one can still train. */
	private int right() { return Math.clamp((int) ((0.5F * DbcPort.get(minecraft.player).formAttr(Formulas.STR) + 1) / (1 + Gear.weight(minecraft.player))), 2, GearBlocks.MAX_GRAVITY); }
	private void exercise(int n) { DbcPortClient.send(ActionPayload.GRAVITY, -1 - n); minecraft.gui.setScreen(null); }
	@Override protected void init() {
		for (int i = 0; i < 6; i++) { int step = STEPS[i]; button(step > 0 ? "+" + step : "" + step, -122 + i * 41, 34, 39, () -> { var m = machine(); if (m != null) set((int) m.gravity + (m.gravity == 1 && step > 1 ? step - 1 : step)); }); }
		button("Right for me", -122, 58, 121, () -> set(right())).setTooltip(Tooltip.create(Component.literal("As heavy as you can train well: it leaves you half your strength")));
		button("Off", 2, 58, 121, () -> set(1));
		for (int i = 0; i < 3; i++) { int n = i; train[i] = button(Training.ROOM[i].name(), -122 + i * 82, 124, 80, () -> exercise(n)); train[i].setTooltip(Tooltip.create(Component.literal(TIPS[i]))); }
		button("Stop training", -60, 160, 120, () -> exercise(3)); tick();
	}
	@Override public void tick() { super.tick(); var m = machine(); if (m == null) { onClose(); return; } boolean on = m.on() && DbcPort.get(minecraft.player).created(); for (Button b : train) b.active = on; }
	@Override public void extractBackground(GuiGraphicsExtractor g) { super.extractBackground(g); int l = width / 2 - 130, t = top(); g.fill(l, t, l + 260, t + 184, 0xE0101828); g.fill(l, t, l + 260, t + 16, 0xFFE07A1F); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) {
		super.extractRenderState(g); var m = machine(); if (m == null) return; int x = width / 2, y = top(); PlayerData d = DbcPort.get(minecraft.player);
		g.centeredText(font, title, x, y + 4, -1); g.centeredText(font, "Gravity: " + (int) m.gravity + " x", x, y + 21, 0xFFFFD84A);
		String power = m.wired() ? "Power: from the building, no fuel needed" : m.fuel.isEmpty() ? m.burning > 0 ? "Last piece of fuel: " + m.burning / 20 + " s" : "No fuel. Use coal, wood or lava on the machine" : "Fuel: " + m.fuel.getCount() + " x " + m.fuel.getHoverName().getString(); g.centeredText(font, power, x, y + 84, 0xFFC8D0E0);
		if (!d.created()) return; float left = Worlds.burden(minecraft.player, d, Formulas.STR, Math.max(1, m.gravity)), pay = Gear.bonus(minecraft.player, d, Math.max(1, m.gravity));
		g.centeredText(font, m.on() ? "Leaves you " + Math.round(left * 100) + "% of your strength" + (left < 0.25F ? ": so heavy that it hurts!" : "") : "Turn the gravity up to train here", x, y + 98, m.on() ? left < 0.25F ? 0xFFFF7060 : 0xFF80FF90 : 0xFFFF9080);
		g.centeredText(font, "Train: heavier pays more", x, y + 112, 0xFFE07A1F);
		for (int i = 0; i < 3; i++) g.centeredText(font, "+" + Training.reward(d, Training.ROOM[i], pay) + " TP", x - 82 + i * 82, y + 147, 0xFFFFD84A);
	}
}
