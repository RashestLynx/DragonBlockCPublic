package dbcport.client;

import dbcport.ActionPayload;
import dbcport.Cheats;
import dbcport.DbcPort;
import dbcport.Forms;
import dbcport.PlayerData;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/** The cheats of /dbc as buttons, for the controller. The server decides whether they are allowed. */
public class CheatScreen extends Screen {
	public CheatScreen() { super(Component.literal("Cheats")); }
	@Override public boolean isPauseScreen() { return false; }
	private int left() { return width / 2 - 160; }
	private int top() { return Math.max(4, height / 2 - 100); }
	private boolean may() { return minecraft.hasSingleplayerServer() || minecraft.player.permissions().hasPermission(net.minecraft.server.permissions.Permissions.COMMANDS_GAMEMASTER); }
	@Override protected void init() {
		for (int i = 0; i < Cheats.PAGE.size(); i++) { int k = i; addRenderableWidget(Button.builder(Component.literal(Cheats.PAGE.get(i).name()), b -> DbcPortClient.send(ActionPayload.CHEAT, k)).bounds(left() + i % 3 * 108, top() + 36 + i / 3 * 24, 104, 20).build()).active = may(); }
		int i = Cheats.PAGE.size(); addRenderableWidget(Button.builder(Component.literal("Back"), b -> minecraft.gui.setScreen(new PadScreen(0))).bounds(left() + i % 3 * 108, top() + 36 + i / 3 * 24, 104, 20).build());
	}
	@Override public void extractBackground(GuiGraphicsExtractor g) { super.extractBackground(g); int l = left() - 6, t = top() - 4; g.fill(l, t, l + 332, t + 204, 0xE0101828); g.fill(l, t, l + 332, t + 16, 0xFFE07A1F); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) {
		super.extractRenderState(g); g.centeredText(font, title, width / 2, top(), -1); PlayerData d = DbcPort.get(minecraft.player); if (!d.created()) return;
		g.centeredText(font, "Level " + String.format("%,d", Forms.level(d.attrs)) + "    Training Points " + String.format("%,d", d.tp), width / 2, top() + 20, 0xFFFFD84A); g.centeredText(font, may() ? "Any number you like: type /dbc level 500 or /dbc tp 50000" : "Only whoever owns this world may cheat", width / 2, top() + 184, may() ? 0xFFC8D0E0 : 0xFFFF9A6A);
	}
}
