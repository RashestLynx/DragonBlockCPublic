package fighterpad;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.platform.Window;
import fighterpad.mixin.KeyMappingAccessor;
import fighterpad.mixin.MouseHandlerAccessor;
import java.nio.IntBuffer;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.components.events.ContainerEventHandler;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonInfo;
import net.minecraft.client.player.LocalPlayer;
import org.lwjgl.sdl.SDLGamepad;
import org.lwjgl.sdl.SDLInit;
import org.lwjgl.sdl.SDLJoystick;

/**
 * Playing Minecraft with an Xbox, PlayStation or Switch controller. The two triggers are extra layers, as in fighting games: every button can do one
 * thing alone and another with the left trigger, the right trigger or both. What it does is a key binding, so the keys of other mods work too.
 */
public final class Pad {
	private Pad() {}
	static final org.slf4j.Logger LOG = org.slf4j.LoggerFactory.getLogger("fighterpad");
	/** Buttons by place, as SDL numbers them. */
	public static final int SOUTH = 0, EAST = 1, WEST = 2, NORTH = 3, BACK = 4, START = 6, LS = 7, RS = 8, LB = 9, RB = 10, UP = 11, DOWN = 12, LEFT = 13, RIGHT = 14, LT = 26, RT = 27, COUNT = 28;
	private static final float DEAD = 0.18F;
	private static long pad; private static int kind; private static double nextLook; private static long last;
	private static final boolean[] now = new boolean[COUNT], latch = new boolean[COUNT], down = new boolean[COUNT], before = new boolean[COUNT], mute = new boolean[COUNT];
	private static final int[] held = new int[COUNT];
	private static float lx, ly, rx, ry; private static boolean active, sneak, moving; private static int clicked = -1; private static float health = -1; private static Screen shown; private static boolean fresh;
	private static final Map<KeyMapping, Boolean> keys = new HashMap<>();

	/** The controller was used last, not mouse or keyboard. */
	public static boolean active() { return active; }
	static boolean connected() { return pad != 0; }
	/** For the test: the open controller. */
	public static long handle() { return pad; }
	/** The keyboard on the screen is open. */
	public static boolean typing() { return Keys.open; }
	public static float cursorX() { Minecraft m = Minecraft.getInstance(); return (float) m.mouseHandler.getScaledXPos(m.getWindow()); }
	public static float cursorY() { Minecraft m = Minecraft.getInstance(); return (float) m.mouseHandler.getScaledYPos(m.getWindow()); }
	public static void mouseMoved() { if (!moving) active = false; }

	// ---- names of the buttons ----
	/** 0 Xbox, 1 PlayStation, 2 Switch */
	static int style() { if (PadOptions.names > 0) return PadOptions.names - 1; return kind >= SDLGamepad.SDL_GAMEPAD_TYPE_PS3 && kind <= SDLGamepad.SDL_GAMEPAD_TYPE_PS5 ? 1 : kind >= SDLGamepad.SDL_GAMEPAD_TYPE_NINTENDO_SWITCH_PRO && kind <= SDLGamepad.SDL_GAMEPAD_TYPE_NINTENDO_SWITCH_JOYCON_PAIR ? 2 : 0; }
	private static final String[][] NAMES = {
		{"A", "B", "X", "Y", "View", "", "Menu", "LS", "RS", "LB", "RB", "D-pad up", "D-pad down", "D-pad left", "D-pad right", "LT", "RT"},
		{"\u2715", "\u25CB", "\u25A1", "\u25B3", "Create", "", "Options", "L3", "R3", "L1", "R1", "D-pad up", "D-pad down", "D-pad left", "D-pad right", "L2", "R2"},
		{"B", "A", "Y", "X", "-", "", "+", "LS", "RS", "L", "R", "D-pad up", "D-pad down", "D-pad left", "D-pad right", "ZL", "ZR"}};
	private static final int[][] TINT = {{0xFF6CC24A, 0xFFE5483C, 0xFF3C8CE5, 0xFFF2C230}, {0xFF7FA8F0, 0xFFF07070, 0xFFE58AC8, 0xFF50D0A8}, {0xFFE8E8E8, 0xFFE8E8E8, 0xFFE8E8E8, 0xFFE8E8E8}};
	public static String name(int b) { return NAMES[style()][b >= LT ? b - LT + 15 : b]; }
	static int tint(int b) { return b < 4 ? TINT[style()][b] : 0xFFD0D8E8; }
	/** Nintendo's controllers confirm with the button on the right. */
	private static int ok() { return style() == 2 ? EAST : SOUTH; }
	private static int cancel() { return style() == 2 ? SOUTH : EAST; }

	// ---- reading the controller, every frame ----
	private static float axis(int i) { float v = SDLGamepad.SDL_GetGamepadAxis(pad, i) / 32767F; return Math.clamp(v, -1, 1); }
	public static void frame(Minecraft mc) {
		long t = System.nanoTime(); float dt = Math.min(0.1F, (t - last) / 1e9F); last = t; double s = t / 1e9;
		if (pad == 0) { if (s < nextLook) return; nextLook = s + 1; open(); if (pad == 0) return; }
		SDLGamepad.SDL_UpdateGamepads();
		if (!SDLGamepad.SDL_GamepadConnected(pad)) { SDLGamepad.SDL_CloseGamepad(pad); pad = 0; java.util.Arrays.fill(now, false); lx = ly = rx = ry = 0; return; }
		boolean any = false;
		for (int i = 0; i < COUNT; i++) { boolean b = i == LT ? axis(4) > 0.35F : i == RT ? axis(5) > 0.35F : i <= RIGHT && SDLGamepad.SDL_GetGamepadButton(pad, i); if (b && !now[i]) latch[i] = true; now[i] = b; any |= b; }
		float x = axis(0), y = axis(1), n = (float) Math.hypot(x, y), k = n < DEAD ? 0 : Math.min(1, (n - DEAD) / (0.95F - DEAD)) / n; lx = x * k; ly = y * k;
		x = axis(2); y = axis(3); n = (float) Math.hypot(x, y); k = n < DEAD ? 0 : Math.min(1, (n - DEAD) / (0.95F - DEAD)) / n; rx = x * k; ry = y * k;
		if (any || lx != 0 || ly != 0 || rx != 0 || ry != 0) { active = true; mc.getFramerateLimitTracker().onInputReceived(); }
		if (mc.gui.overlay() != null) return;
		if (mc.gui.screen() == null) {
			if (mc.player == null || mc.isPaused()) return;
			float r = (float) Math.hypot(rx, ry); if (r > 0) { double v = Math.pow(r, 0.8) * 1250 * PadOptions.speed * dt; mc.player.turn(rx * v, ry * v * 0.75 * (PadOptions.invert ? -1 : 1)); }
		} else if ((lx != 0 || ly != 0) && !Keys.open) {
			Window w = mc.getWindow(); double v = Math.hypot(lx, ly) * w.getScreenHeight() * 1.1 * dt; MouseHandlerAccessor m = (MouseHandlerAccessor) mc.mouseHandler; point(mc, m.fighterpad$x() + lx * v, m.fighterpad$y() + ly * v);
		}
	}
	private static void open() {
		if (SDLInit.SDL_WasInit(SDLInit.SDL_INIT_GAMEPAD) == 0) { if (!SDLInit.SDL_InitSubSystem(SDLInit.SDL_INIT_GAMEPAD)) { nextLook = Double.MAX_VALUE; Pad.LOG.warn("No controller support: {}", org.lwjgl.sdl.SDLError.SDL_GetError()); return; } SDLGamepad.SDL_SetGamepadEventsEnabled(false); SDLJoystick.SDL_SetJoystickEventsEnabled(false); }
		SDLJoystick.SDL_UpdateJoysticks(); if (!SDLGamepad.SDL_HasGamepad()) return;
		IntBuffer ids = SDLGamepad.SDL_GetGamepads(); if (ids == null || !ids.hasRemaining()) return;
		pad = SDLGamepad.SDL_OpenGamepad(ids.get(0)); if (pad == 0) return; kind = SDLGamepad.SDL_GetGamepadType(pad); Pad.LOG.info("Controller: {} (type {})", SDLGamepad.SDL_GetGamepadName(pad), kind);
	}
	private static void point(Minecraft mc, double x, double y) {
		Window w = mc.getWindow(); x = Math.clamp(x, 0, w.getScreenWidth() - 1); y = Math.clamp(y, 0, w.getScreenHeight() - 1); MouseHandlerAccessor m = (MouseHandlerAccessor) mc.mouseHandler;
		moving = true; mc.mouseHandler.onMove(w.handle(), x, y, x - m.fighterpad$x(), y - m.fighterpad$y()); moving = false;
	}
	private static void pointGui(Minecraft mc, double x, double y) { Window w = mc.getWindow(); point(mc, x * w.getScreenWidth() / w.getGuiScaledWidth(), y * w.getScreenHeight() / w.getGuiScaledHeight()); }

	// ---- what the buttons do, every tick ----
	private static boolean hit(int b) { return down[b] && !before[b]; }
	/** Pressed now, and again and again while held. */
	private static boolean step(int b) { return hit(b) || down[b] && held[b] > 7 && held[b] % 2 == 0; }
	public static void tick(Minecraft mc) {
		Screen s = mc.gui.screen();
		for (int i = 0; i < COUNT; i++) { before[i] = down[i]; boolean b = now[i] || latch[i]; latch[i] = false; if (!b) mute[i] = false; down[i] = b && !mute[i]; held[i] = down[i] ? held[i] + 1 : 0; }
		if (s != shown) { // whatever is still pressed belonged to the last screen
			boolean was = shown == null, own = clicked >= 0; shown = s; fresh = true; Keys.open = false; if (own) { clicked = -1; }
			for (int i = 0; i < COUNT; i++) if (now[i] && !(s == null && (i == LT || i == RT))) { mute[i] = true; down[i] = false; }
			if (s != null) letGo();
		}
		if (mc.gui.overlay() != null) return;
		if (s == null) { fresh = false; if (mc.player != null && mc.player.isAlive()) world(mc, mc.player); else letGo(); } else screen(mc, s);
	}
	private static void letGo() { for (var e : keys.entrySet()) if (e.getValue()) { e.getKey().setDown(false); e.setValue(false); } sneak = false; }
	private static void hold(KeyMapping k, boolean on) {
		boolean was = keys.getOrDefault(k, false);
		if (on) { if (!was) ((KeyMappingAccessor) k).fighterpad$clicks(((KeyMappingAccessor) k).fighterpad$clicks() + 1); if (!k.isDown()) k.setDown(true); } else if (was) k.setDown(false);
		keys.put(k, on);
	}
	private static void tap(KeyMapping k) { ((KeyMappingAccessor) k).fighterpad$clicks(((KeyMappingAccessor) k).fighterpad$clicks() + 1); }
	private static boolean flying(LocalPlayer p) { return p.getAbilities().flying; }

	/** 0 no trigger, 1 left, 2 right, 3 both. A trigger only counts as a layer if something lies on it; otherwise it is a button like the others. */
	private static int layer() { return (down[LT] && Binds.layer(1) ? 1 : 0) | (down[RT] && Binds.layer(2) ? 2 : 0); }
	private static void world(Minecraft mc, LocalPlayer p) {
		int l = layer(); Map<KeyMapping, Boolean> want = new HashMap<>();
		for (int i = 0; i < COUNT; i++) {
			if (i > RIGHT && i < LT || (i == LT || i == RT) && Binds.layer(i == LT ? 1 : 2)) continue;
			String a = Binds.of(l, i); if (a.isEmpty()) continue;
			switch (a) {
				case "jump", "sprint" -> { } // read with the movement
				case "sneak" -> { if (hit(i) && !flying(p) && !p.isPassenger()) sneak = !sneak; }
				case "slot_next", "slot_previous" -> { int s = p.getInventory().getSelectedSlot(); if (step(i)) p.getInventory().setSelectedSlot((s + (a.equals("slot_next") ? 1 : 8)) % 9); }
				case "pause" -> { if (hit(i)) { mc.gui.setPauseScreen(false, false); return; } }
				case "controller_menu" -> { if (hit(i)) { mc.gui.setScreen(new PadScreen(false)); return; } }
				default -> { KeyMapping k = Binds.key(a); if (k == null) break; if (Binds.repeats(a)) { if (step(i)) tap(k); } else want.merge(k, down[i], Boolean::logicalOr); }
			}
		}
		for (KeyMapping k : List.copyOf(keys.keySet())) if (!want.containsKey(k)) hold(k, false); // its trigger was let go
		want.forEach(Pad::hold); if (flying(p) || p.isPassenger()) sneak = false;
		float h = p.getHealth() + p.getAbsorptionAmount(); if (health >= 0 && h < health && active && PadOptions.rumble && pad != 0) { short v = (short) (int) (Math.min(1, 0.3F + (health - h) / 10) * 0xFFFF); SDLGamepad.SDL_RumbleGamepad(pad, v, v, 160); } health = h;
	}
	private static boolean pressed(String action) { if (shown != null || pad == 0) return false; int l = layer(); for (int i = 0; i < COUNT; i++) if (down[i] && Binds.of(l, i).equals(action)) return true; return false; }

	/** Called after the game has read the movement keys. Gives {forward, left} or null. */
	public static float[] move() { return pad == 0 || shown != null || lx == 0 && ly == 0 ? null : new float[] {-ly, -lx}; }
	public static boolean jump() { return pressed("jump"); }
	public static boolean sneak(LocalPlayer p) { return shown == null && (sneak || (flying(p) || p.isPassenger()) && pressed("sneak")); }
	public static boolean boost() { return pressed("sprint"); }

	// ---- menus ----
	private static void screen(Minecraft mc, Screen s) {
		if (pad == 0) return; long w = mc.getWindow().handle();
		if (fresh && active) { fresh = false; int[] c = nearest(s, s.width / 2, s.height / 2, 0, 0); if (c != null) pointGui(mc, c[0], c[1]); if (s instanceof net.minecraft.client.gui.screens.ChatScreen || s instanceof net.minecraft.client.gui.screens.inventory.AbstractSignEditScreen) Keys.open = true; }
		if (Keys.open) { typing(s); return; }
		MouseButtonInfo left = new MouseButtonInfo(InputConstants.MOUSE_BUTTON_LEFT, 0), right = new MouseButtonInfo(InputConstants.MOUSE_BUTTON_RIGHT, 0), shift = new MouseButtonInfo(InputConstants.MOUSE_BUTTON_LEFT, InputConstants.MOD_SHIFT);
		if (clicked >= 0 && !down[clicked]) { int c = clicked; clicked = -1; mc.mouseHandler.onButton(w, c == WEST ? right : c == NORTH ? shift : left, InputConstants.RELEASE); if (c == ok() && mc.gui.screen() == s && focus(s) instanceof EditBox) Keys.open = true; if (mc.gui.screen() != s) return; }
		if (clicked < 0) for (int b : new int[] {ok(), WEST, NORTH}) if (hit(b)) { clicked = b; mc.mouseHandler.onButton(w, b == WEST ? right : b == NORTH ? shift : left, InputConstants.PRESS); return; }
		if (hit(cancel()) || hit(START) || hit(BACK) && s instanceof PadScreen) { s.keyPressed(ESC); return; }
		if (hit(LS)) { Keys.open = true; return; }
		for (int b = UP; b <= RIGHT; b++) if (step(b)) { int dx = b == LEFT ? -1 : b == RIGHT ? 1 : 0, dy = b == UP ? -1 : b == DOWN ? 1 : 0; int[] c = nearest(s, cursorX(), cursorY(), dx, dy); if (c != null) pointGui(mc, c[0], c[1]); else if (dy != 0) mc.mouseHandler.onScroll(w, 0, -dy); }
		if (Math.abs(ry) > 0.2F) mc.mouseHandler.onScroll(w, 0, -ry * 0.7); if (step(LB)) mc.mouseHandler.onScroll(w, 0, 3); if (step(RB)) mc.mouseHandler.onScroll(w, 0, -3);
	}
	static final KeyEvent ESC = new KeyEvent(InputConstants.KEY_ESCAPE, 27, 0, false);
	private static GuiEventListener focus(Screen s) { GuiEventListener f = s; while (f instanceof ContainerEventHandler c && c.getFocused() != null) f = c.getFocused(); return f; }
	/** The middle of the closest thing to click in a direction (0, 0: anywhere). */
	private static int[] nearest(Screen s, float x, float y, int dx, int dy) {
		List<int[]> all = new ArrayList<>(); collect(s, all, s.width, s.height, 0); int[] best = null; double least = Double.MAX_VALUE;
		for (int[] c : all) {
			double a = c[0] - x, b = c[1] - y, along = a * dx + b * dy, side = Math.abs(a * dy) + Math.abs(b * dx), far;
			if (dx == 0 && dy == 0) far = Math.hypot(a, b); else { // a wide button above or below counts as straight ahead
				if (along < 3) continue; side = Math.max(0, side - (dy != 0 ? c[2] : c[3]) / 2.0 + 1); far = along + side * 2.5; }
			if (far < least) { least = far; best = c; }
		}
		return best;
	}
	private static void collect(ContainerEventHandler from, List<int[]> out, int w, int h, int deep) {
		for (GuiEventListener e : from.children()) {
			if (e instanceof net.minecraft.client.gui.components.AbstractWidget a && !a.isActive()) continue;
			if (e instanceof ContainerEventHandler c && !c.children().isEmpty() && deep < 6) { collect(c, out, w, h, deep + 1); if (!(e instanceof net.minecraft.client.gui.components.ObjectSelectionList.Entry<?>)) continue; }
			var r = e.getRectangle(); int x = r.left() + r.width() / 2, y = r.top() + r.height() / 2; if (r.width() > 2 && r.height() > 2 && x >= 0 && y >= 0 && x < w && y < h) out.add(new int[] {x, y, r.width(), r.height()});
		}
	}

	/** A keyboard on the screen. */
	private static final class Keys {
		static boolean open, big; static int row = 1, col = 4;
		static final String[] ROWS = {"1234567890", "qwertyuiop", "asdfghjkl'", "zxcvbnm,.?", "/-_:;!@#&+"};
		static final String[] LAST = {"Shift", "Space", "Delete", "Enter", "Close"};
	}
	private static void typing(Screen s) {
		if (step(UP) || stickStep(0, -1)) Keys.row = (Keys.row + 5) % 6; if (step(DOWN) || stickStep(0, 1)) Keys.row = (Keys.row + 1) % 6;
		if (step(LEFT) || stickStep(-1, 0)) Keys.col = (Keys.col + 9) % 10; if (step(RIGHT) || stickStep(1, 0)) Keys.col = (Keys.col + 1) % 10;
		if (hit(START)) { key(s, InputConstants.KEY_RETURN, 13); return; } if (hit(cancel()) || hit(LS)) { Keys.open = false; if (s instanceof net.minecraft.client.gui.screens.ChatScreen) s.keyPressed(ESC); return; }
		if (step(WEST)) key(s, InputConstants.KEY_BACKSPACE, 8); if (step(NORTH)) type(s, ' '); if (hit(LB) || hit(RB)) Keys.big = !Keys.big;
		if (!step(ok())) return;
		if (Keys.row < 5) { char c = Keys.ROWS[Keys.row].charAt(Keys.col); type(s, Keys.big ? Character.toUpperCase(c) : c); return; }
		switch (Keys.col / 2) { case 0 -> Keys.big = !Keys.big; case 1 -> type(s, ' '); case 2 -> key(s, InputConstants.KEY_BACKSPACE, 8); case 3 -> key(s, InputConstants.KEY_RETURN, 13); default -> Keys.open = false; }
	}
	private static int stickHeld;
	private static boolean stickStep(int x, int y) { boolean on = x != 0 ? lx * x > 0.6F && Math.abs(lx) > Math.abs(ly) : ly * y > 0.6F && Math.abs(ly) >= Math.abs(lx); if (Math.hypot(lx, ly) < 0.5) { stickHeld = 0; return false; } return on && (stickHeld++ == 0 || stickHeld > 7 && stickHeld % 2 == 0); }
	private static void type(Screen s, char c) { s.charTyped(new net.minecraft.client.input.CharacterEvent(c)); }
	private static void key(Screen s, int k, int code) { s.keyPressed(new KeyEvent(k, code, 0, false)); }

	// ---- drawing ----
	/** Over every menu: the pointer, the keyboard and what the buttons do. */
	static void draw(Screen s, GuiGraphicsExtractor g) {
		if (!active || pad == 0) return; Minecraft mc = Minecraft.getInstance(); var f = mc.font; g.nextStratum();
		if (Keys.open) {
			int w = 232, x = s.width / 2 - w / 2, y = Math.max(2, s.height - 142); if (s instanceof net.minecraft.client.gui.screens.ChatScreen) y -= 16; g.fill(x - 4, y - 4, x + w + 4, y + 122, 0xF0101828); g.fill(x - 4, y - 4, x + w + 4, y - 2, 0xFFE07A1F);
			for (int r = 0; r < 5; r++) for (int c = 0; c < 10; c++) { boolean on = r == Keys.row && c == Keys.col; int a = x + c * 23, b = y + r * 18; g.fill(a, b, a + 21, b + 16, on ? 0xFFE07A1F : 0xFF2A3550); char k = Keys.ROWS[r].charAt(c); g.centeredText(f, String.valueOf(Keys.big ? Character.toUpperCase(k) : k), a + 11, b + 4, -1); }
			for (int c = 0; c < 5; c++) { boolean on = Keys.row == 5 && Keys.col / 2 == c; int a = x + c * 46, b = y + 90; g.fill(a, b, a + 44, b + 16, on ? 0xFFE07A1F : c == 0 && Keys.big ? 0xFF4A6AA0 : 0xFF2A3550); g.centeredText(f, Keys.LAST[c], a + 22, b + 4, -1); }
			hints(g, x, y + 110, ok(), "Type", WEST, "Delete", NORTH, "Space", START, "Enter", cancel(), "Close"); return;
		}
		int y0; if (s instanceof net.minecraft.client.gui.screens.inventory.AbstractContainerScreen<?>) { if (clear(s, y0 = s.height - 13) || clear(s, y0 = 0)) hints(g, 4, y0 + 2, ok(), "Take", WEST, "Half / one", NORTH, "Quick move", cancel(), "Close"); }
		else if (clear(s, y0 = s.height - 13) || clear(s, y0 = 0)) hints(g, 4, y0 + 2, ok(), "Select", cancel(), "Back", LS, "Keyboard");
		int x = (int) cursorX(), y = (int) cursorY(); for (int i = 0; i < 11; i++) { int n = i < 8 ? i : 11 - i; g.fill(x - 1, y + i - 1, x + n + 2, y + i + 2, 0xFF101010); } for (int i = 0; i < 11; i++) { int n = i < 8 ? i : 10 - i; g.fill(x, y + i, x + Math.max(1, n) , y + i + 1, 0xFFFFB347); }
	}
	/** No button lies where the line of hints would be. */
	private static boolean clear(Screen s, int y) { List<int[]> all = new ArrayList<>(); collect(s, all, s.width, s.height, 0); for (int[] c : all) if (c[0] - c[2] / 2 < 190 && c[1] + c[3] / 2 > y && c[1] - c[3] / 2 < y + 13) return false; return true; }
	private static int hints(GuiGraphicsExtractor g, int x, int y, Object... parts) {
		var f = Minecraft.getInstance().font; int w = 0; for (Object o : parts) w += f.width(o instanceof Integer b ? name(b) : (String) o) + (o instanceof Integer ? 3 : 9);
		g.fill(x - 3, y - 2, x + w, y + 10, 0xB0000000); for (Object o : parts) { String t = o instanceof Integer b ? name(b) : (String) o; g.text(f, t, x, y, o instanceof Integer b ? tint(b) : -1); x += f.width(t) + (o instanceof Integer ? 3 : 9); } return x;
	}
	/** In the world: what lies on the face buttons while a trigger is held. */
	static void hud(GuiGraphicsExtractor g, Minecraft mc) {
		if (!active || pad == 0 || mc.gui.screen() != null || !PadOptions.hints) return; int l = layer(); if (l == 0) return; String[] t = new String[4]; boolean any = false; for (int i = 0; i < 4; i++) { t[i] = Binds.title(Binds.of(l, i)); any |= !t[i].equals("-"); }
		if (any) diamond(g, mc, g.guiWidth(), g.guiHeight(), Binds.layerName(l), t);
	}
	private static void diamond(GuiGraphicsExtractor g, Minecraft mc, int w, int h, String title, String[] t) {
		int cw = Math.min(101, w / 4), x = w - cw * 2 - 10, y = h - 156; int[][] at = {{x + cw / 2 + 2, y + 56}, {x + cw + 4, y + 36}, {x, y + 36}, {x + cw / 2 + 2, y + 16}};
		g.fill(x - 4, y - 2, w - 2, y + 11, 0xC0E07A1F); g.centeredText(mc.font, title, (x + w) / 2 - 2, y + 1, -1);
		for (int i = 0; i < 4; i++) { int a = at[i][0], b = at[i][1]; g.fill(a, b, a + cw, b + 17, down[i] ? 0xF0E07A1F : 0xC0101828); g.fill(a, b, a + 2, b + 17, tint(i)); g.text(mc.font, name(i), a + 5, b + 5, tint(i)); int room = cw - 20; String s = t[i]; if (mc.font.width(s) > room) { while (s.length() > 2 && mc.font.width(s + ".") > room) s = s.substring(0, s.length() - 1); s += "."; } g.text(mc.font, s, a + 17, b + 5, -1); }
	}
}
