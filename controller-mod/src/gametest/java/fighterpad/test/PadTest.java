package fighterpad.test;

import static fighterpad.Pad.*;

import fighterpad.PadScreen;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.client.gui.components.AbstractWidget;
import org.lwjgl.sdl.SDLGamepad;
import org.lwjgl.sdl.SDLHints;
import org.lwjgl.sdl.SDLJoystick;
import org.lwjgl.sdl.SDL_VirtualJoystickDesc;

/** Plays in the real game with a controller made of software. No key and no mouse is used. */
public final class PadTest implements FabricClientGameTest {
	private static long joy;
	private static void yes(String what, boolean ok, Object seen) { if (!ok) throw new AssertionError(what + " (saw " + seen + ")"); System.out.println("[PAD-TEST] ok: " + what + " (" + seen + ")"); }
	private static void set(ClientGameTestContext c, int b, boolean on) { c.runOnClient(m -> { if (b >= LT) SDLJoystick.SDL_SetJoystickVirtualAxis(joy, b - LT + 4, (short) (on ? 32767 : -32768)); else SDLJoystick.SDL_SetJoystickVirtualButton(joy, b, on); }); }
	private static void tap(ClientGameTestContext c, int b) { set(c, b, true); c.waitTicks(2); set(c, b, false); c.waitTicks(3); }
	private static void stick(ClientGameTestContext c, int first, double x, double y) { c.runOnClient(m -> { SDLJoystick.SDL_SetJoystickVirtualAxis(joy, first, (short) (x * 32767)); SDLJoystick.SDL_SetJoystickVirtualAxis(joy, first + 1, (short) (y * 32767)); }); }
	private static String screen(ClientGameTestContext c) { return c.computeOnClient(m -> m.gui.screen() == null ? "none" : m.gui.screen().getClass().getSimpleName()); }
	private static double z(ClientGameTestContext c) { return c.computeOnClient(m -> m.player.getZ() + m.player.getX() * 1000); }
	private static void click(ClientGameTestContext c, String name) {
		for (int i = 0; i < 80; i++) {
			float[] d = c.computeOnClient(m -> { for (var e : m.gui.screen().children()) if (e instanceof AbstractWidget w && w.getMessage().getString().startsWith(name)) return new float[] {w.getX() + w.getWidth() / 2F - cursorX(), w.getY() + w.getHeight() / 2F - cursorY()}; return null; });
			if (d == null) throw new AssertionError("no button " + name + " on " + screen(c)); double n = Math.hypot(d[0], d[1]); if (Math.abs(d[0]) < 12 && Math.abs(d[1]) < 6) { stick(c, 0, 0, 0); c.waitTicks(2); tap(c, SOUTH); return; }
			double v = Math.clamp(n / 60, 0.3, 1); stick(c, 0, d[0] / n * v, d[1] / n * v); c.waitTicks(1);
		}
		throw new AssertionError("the pointer never reached " + name);
	}
	@Override public void runTest(ClientGameTestContext c) {
		c.runOnClient(m -> {
			SDLHints.SDL_SetHint(SDLHints.SDL_HINT_JOYSTICK_ALLOW_BACKGROUND_EVENTS, "1"); SDL_VirtualJoystickDesc d = SDL_VirtualJoystickDesc.calloc(); d.version(SDL_VirtualJoystickDesc.SIZEOF).type((short) 1).naxes((short) 6).nbuttons((short) 15).button_mask(0x7FFF).axis_mask(0x3F);
			org.lwjgl.system.JNI.invokePI(d.address(), SDLJoystick.Functions.AttachVirtualJoystick); d.free();
		});
		for (int i = 0; i < 100 && c.computeOnClient(m -> handle()) == 0; i++) c.waitTicks(1); joy = c.computeOnClient(m -> handle() == 0 ? 0L : SDLGamepad.SDL_GetGamepadJoystick(handle())); yes("the controller is found", joy != 0, joy); set(c, LT, false); set(c, RT, false); c.waitTicks(3);
		try (TestSingleplayerContext w = c.worldBuilder().create()) {
			var s = w.getServer(); s.runCommand("gamemode survival @p"); c.waitTicks(40);
			double a = z(c); stick(c, 0, 0, -1); c.waitTicks(20); stick(c, 0, 0, 0); c.waitTicks(3); yes("the left stick walks", Math.abs(z(c) - a) > 1, z(c) - a);
			float yaw = c.computeOnClient(m -> m.player.getYRot()); stick(c, 2, 1, 0); c.waitTicks(10); stick(c, 2, 0, 0); float turned = c.computeOnClient(m -> m.player.getYRot()) - yaw; yes("the right stick looks", Math.abs(turned) > 10, turned);
			double y = c.computeOnClient(m -> m.player.getY()); set(c, SOUTH, true); c.waitTicks(4); double y1 = c.computeOnClient(m -> m.player.getY()); set(c, SOUTH, false); c.waitTicks(15); yes("A jumps", y1 > y + 0.4, y1 - y);
			int slot = c.computeOnClient(m -> m.player.getInventory().getSelectedSlot()); tap(c, RIGHT); yes("the D-pad chooses items", c.computeOnClient(m -> m.player.getInventory().getSelectedSlot()) == (slot + 1) % 9, slot);
			tap(c, LS); yes("LS sneaks", c.computeOnClient(m -> m.player.isShiftKeyDown()), ""); tap(c, LS); yes("and stands up", !c.computeOnClient(m -> m.player.isShiftKeyDown()), "");
			set(c, WEST, true); c.waitTicks(3); yes("X punches", c.computeOnClient(m -> m.options.keyAttack.isDown()), ""); set(c, WEST, false); c.waitTicks(3); yes("and lets go", !c.computeOnClient(m -> m.options.keyAttack.isDown()), "");
			set(c, LT, true); c.waitTicks(4); c.takeScreenshot("trigger"); tap(c, SOUTH); set(c, LT, false); c.waitTicks(4); yes("LT and A open the chat", screen(c).equals("ChatScreen"), screen(c)); yes("with the keyboard", c.computeOnClient(m -> typing()), ""); c.takeScreenshot("chat"); tap(c, EAST); c.waitTicks(3); yes("B closes it", screen(c).equals("none"), screen(c));
			tap(c, UP); c.waitTicks(3); yes("the inventory opens", screen(c).equals("InventoryScreen"), screen(c)); tap(c, EAST); c.waitTicks(3);
			tap(c, BACK); yes("the controller menu opens", screen(c).equals("PadScreen"), screen(c)); c.takeScreenshot("menu"); click(c, "All buttons"); c.waitTicks(3); c.takeScreenshot("buttons"); click(c, "Back"); c.waitTicks(3); click(c, "Classic layout"); c.waitTicks(3); tap(c, EAST); c.waitTicks(3);
			set(c, RT, true); c.waitTicks(3); yes("in the classic layout RT punches", c.computeOnClient(m -> m.options.keyAttack.isDown()), ""); set(c, RT, false); c.waitTicks(3); tap(c, START); c.waitTicks(3); yes("Start pauses", screen(c).equals("PauseScreen"), screen(c)); System.out.println("[PAD-TEST] ALL PASSED");
		}
	}
}
