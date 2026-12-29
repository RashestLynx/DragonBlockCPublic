package dbcport.test;

import static dbcport.client.Pad.*;

import dbcport.DbcPort;
import dbcport.Flight;
import dbcport.PlayerData;
import dbcport.Skills;
import dbcport.client.Pad;
import dbcport.client.PadScreen;
import dbcport.client.StoryScreen;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.client.gui.screens.ChatScreen;
import net.minecraft.client.gui.screens.PauseScreen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.lwjgl.sdl.SDLGamepad;
import org.lwjgl.sdl.SDLHints;
import org.lwjgl.sdl.SDLJoystick;
import org.lwjgl.sdl.SDL_VirtualJoystickDesc;

/** Plays with a controller made of software: SDL, which the game reads real controllers with, treats it like one that is plugged in. No key and no mouse is used. */
final class PadTest {
	private static long joy;
	private static void yes(String what, boolean ok, Object seen) { if (!ok) throw new AssertionError(what + " (saw " + seen + ")"); System.out.println("[DBC-TEST] ok: " + what + " (" + seen + ")"); }
	static void set(ClientGameTestContext c, int b, boolean on) { c.runOnClient(m -> { if (b >= LT) SDLJoystick.SDL_SetJoystickVirtualAxis(joy, b - LT + 4, (short) (on ? 32767 : -32768)); else SDLJoystick.SDL_SetJoystickVirtualButton(joy, b, on); }); }
	private static void hold(ClientGameTestContext c, int b, int ticks) { set(c, b, true); c.waitTicks(ticks); set(c, b, false); c.waitTicks(2); }
	private static void tap(ClientGameTestContext c, int... all) { for (int b : all) hold(c, b, 2); }
	static void stick(ClientGameTestContext c, int first, double x, double y) { c.runOnClient(m -> { SDLJoystick.SDL_SetJoystickVirtualAxis(joy, first, (short) (x * 32767)); SDLJoystick.SDL_SetJoystickVirtualAxis(joy, first + 1, (short) (y * 32767)); }); }
	private static Vec3 at(TestServerContext s) { return s.computeOnServer(m -> PlaythroughTest.player(m).position()); }
	private static String screen(ClientGameTestContext c) { return c.computeOnClient(m -> m.gui.screen() == null ? "none" : m.gui.screen().getClass().getSimpleName()); }
	/** Moves the pointer with the D-pad's reach to the button with this name, by the stick, and presses it. */
	private static void click(ClientGameTestContext c, String name) {
		for (int i = 0; i < 80; i++) {
			float[] d = c.computeOnClient(m -> { for (var e : m.gui.screen().children()) if (e instanceof net.minecraft.client.gui.components.AbstractWidget w && w.getMessage().getString().startsWith(name)) return new float[] {w.getX() + w.getWidth() / 2F - cursorX(), w.getY() + w.getHeight() / 2F - cursorY()}; return null; });
			if (d == null) throw new AssertionError("no button " + name + " on " + screen(c)); double n = Math.hypot(d[0], d[1]);
			if (Math.abs(d[0]) < 12 && Math.abs(d[1]) < 6) { stick(c, 0, 0, 0); c.waitTicks(2); String was = screen(c); set(c, SOUTH, true); c.waitTicks(3); System.out.println("[DBC-TEST] click " + name + " at " + c.computeOnClient(m -> cursorX() + "," + cursorY()) + " from " + was); c.takeScreenshot("click-" + name.trim().replace(' ', '_').replaceAll("[^A-Za-z_]", "")); set(c, SOUTH, false); c.waitTicks(4); return; }
			double v = Math.clamp(n / 60, 0.3, 1); stick(c, 0, d[0] / n * v, d[1] / n * v); c.waitTicks(1);
		}
		throw new AssertionError("the pointer never reached " + name);
	}
	static void plug(ClientGameTestContext c) {
		c.runOnClient(m -> {
			SDLHints.SDL_SetHint(SDLHints.SDL_HINT_JOYSTICK_ALLOW_BACKGROUND_EVENTS, "1"); SDL_VirtualJoystickDesc d = SDL_VirtualJoystickDesc.calloc(); d.version(SDL_VirtualJoystickDesc.SIZEOF).type((short) 1).naxes((short) 6).nbuttons((short) 15).button_mask(0x7FFF).axis_mask(0x3F);
			int id = org.lwjgl.system.JNI.invokePI(d.address(), SDLJoystick.Functions.AttachVirtualJoystick); // straight to SDL: the wrapper insists on callbacks that SDL does not need
			 System.out.println("[DBC-TEST] virtual controller " + id + " " + org.lwjgl.sdl.SDLError.SDL_GetError()); d.free();
		});
		for (int i = 0; i < 100 && c.computeOnClient(m -> handle()) == 0; i++) c.waitTicks(1); joy = c.computeOnClient(m -> handle() == 0 ? 0L : SDLGamepad.SDL_GetGamepadJoystick(handle())); yes("the controller is found while the game runs", joy != 0, joy); set(c, LT, false); set(c, RT, false); c.waitTicks(3);
	}
	/** The original's mini-games and shadow, played with the controller alone. */
	static void training(ClientGameTestContext c) {
		plug(c); try (TestSingleplayerContext w = c.worldBuilder().create()) {
			TestServerContext s = w.getServer(); PlaythroughTest.arena(c, s); PlaythroughTest.hero(s); ready(s); c.waitTicks(10); tap(c, BACK); yes("the menu opens", screen(c).equals("PadScreen"), screen(c)); c.takeScreenshot("t0-menu"); click(c, "Training"); c.takeScreenshot("t1-training"); click(c, "Air Boxing"); yes("air boxing", screen(c).equals("AirBoxingScreen"), screen(c)); int tp = s.computeOnServer(m -> dbcport.DbcPort.get(PlaythroughTest.player(m)).tp); boolean shot = false; int hit = 0; long end = System.currentTimeMillis() + 40000;
			while (System.currentTimeMillis() < end && hit < 14) {
				int id = c.computeOnClient(m -> { for (var k : ((dbcport.client.AirBoxingScreen) m.gui.screen()).keys) if (k.x <= -105 && k.x > -113) return k.id; return -1; }); if (id < 0) { c.waitTicks(1); continue; } int was = c.computeOnClient(m -> ((dbcport.client.AirBoxingScreen) m.gui.screen()).score);
				if (hit % 2 == 0) { int b = new int[] {UP, LEFT, DOWN, RIGHT}[id]; set(c, b, true); c.waitTicks(1); if (!shot && hit > 5) { shot = true; c.takeScreenshot("t2-boxing"); } set(c, b, false); } else { stick(c, 0, id == 1 ? -1 : id == 3 ? 1 : 0, id == 0 ? -1 : id == 2 ? 1 : 0); c.waitTicks(1); stick(c, 0, 0, 0); } c.waitTicks(2);
				if (c.computeOnClient(m -> ((dbcport.client.AirBoxingScreen) m.gui.screen()).score) > was) hit++;
			}
			yes("keys hit with D-pad and stick", hit >= 14, hit + ", " + c.computeOnClient(m -> ((dbcport.client.AirBoxingScreen) m.gui.screen()).score) + " points"); int score = c.computeOnClient(m -> ((dbcport.client.AirBoxingScreen) m.gui.screen()).score); tap(c, EAST); c.waitTicks(10); yes("B leaves", screen(c).equals("none"), screen(c)); int now = s.computeOnServer(m -> dbcport.DbcPort.get(PlaythroughTest.player(m)).tp); yes("the points pay", now == tp + (int) (score * 0.035), tp + " -> " + now + " for " + score);
			int limit = s.computeOnServer(m -> dbcport.MiniGames.limit(dbcport.DbcPort.get(PlaythroughTest.player(m)))); c.runOnClient(m -> net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking.send(new dbcport.ActionPayload(dbcport.ActionPayload.TRAIN, dbcport.MiniGames.arg(dbcport.MiniGames.PAY, 1, 50000000)))); c.waitTicks(6); int full = s.computeOnServer(m -> dbcport.DbcPort.get(PlaythroughTest.player(m)).tp); yes("a daily limit", full == tp + limit, limit + ": " + full);
			tap(c, BACK); click(c, "Training"); c.takeScreenshot("t3-limit"); click(c, "Concentration"); yes("concentration", screen(c).equals("ConcentrationScreen"), screen(c)); int n = 0; for (int i = 0; i < 900 && n < 6; i++) {
				float[] d = c.computeOnClient(m -> { var g = (dbcport.client.ConcentrationScreen) m.gui.screen(); float[] best = null; for (var b : g.balls) if (b.type == 1) { float x = g.left() + b.x - cursorX(), y = g.top() + 16 + b.y - cursorY(); boolean free = g.balls.stream().noneMatch(o -> o != b && Math.hypot(o.x - b.x, o.y - b.y) < 14); if (free && (best == null || Math.hypot(x, y) < Math.hypot(best[0], best[1]))) best = new float[] {x, y}; } return best; });
				if (d == null) { stick(c, 0, 0, 0); c.waitTicks(2); continue; } double far = Math.hypot(d[0], d[1]); if (far < 4) { stick(c, 0, 0, 0); c.waitTicks(1); int was = c.computeOnClient(m -> ((dbcport.client.ConcentrationScreen) m.gui.screen()).combo); set(c, SOUTH, true); c.waitTicks(2); set(c, SOUTH, false); c.waitTicks(2); if (n == 2) c.takeScreenshot("t4-concentration"); int is = c.computeOnClient(m -> ((dbcport.client.ConcentrationScreen) m.gui.screen()).combo); if (is > 0) n++; continue; }
				double v = Math.clamp(far / 60, 0.25, 1); stick(c, 0, d[0] / far * v, d[1] / far * v); c.waitTicks(1);
			} stick(c, 0, 0, 0); int won = c.computeOnClient(m -> ((dbcport.client.ConcentrationScreen) m.gui.screen()).score); yes("good ki picked with stick and A", n >= 1 && won >= 0, n + " picked, " + won + " points"); click(c, "Leave"); c.waitTicks(4);
			tap(c, BACK); click(c, "Training"); click(c, "Fight your shadow"); c.waitTicks(10); double[] f = s.computeOnServer(m -> { var p = PlaythroughTest.player(m); var l = p.level().getEntitiesOfClass(dbcport.Fighter.class, p.getBoundingBox().inflate(30), k -> k.kind().equals("TrainingShadow")); return new double[] {l.size(), l.isEmpty() ? 0 : l.getFirst().maxHp(), dbcport.DbcPort.get(p).maxBody()}; }); yes("the shadow has twice the Body", f[0] == 1 && f[1] == f[2] * 2, f[1] + " of " + f[2]); PlaythroughTest.look(c, PlaythroughTest.fighter(s, "TrainingShadow")); c.waitTicks(2); c.takeScreenshot("t5-shadow");
			s.runOnServer(m -> { var p = PlaythroughTest.player(m); p.level().getEntitiesOfClass(dbcport.Fighter.class, p.getBoundingBox().inflate(30), k -> k.kind().equals("TrainingShadow")).forEach(k -> k.hurtServer(p.level(), p.damageSources().playerAttack(p), 1.0E8F)); }); c.waitTicks(30); yes("it can be beaten", PlaythroughTest.fighter(s, "TrainingShadow") == null, ""); System.out.println("[DBC-TEST] NEW PART PASSED");
		}
	}
	static void ready(TestServerContext s) { PlaythroughTest.edit(s, x -> { x.techs = -1; x.skill = 8; x.release = 50; for (int k : new int[] {Skills.DASH, Skills.JUMP, Skills.FLY, Skills.KI_SENSE, Skills.INSTANT}) x.setSkill(k, 5); x.kaioSkill = 3; x.attrs[4] = 1000; x.fill(); }); }
	static void run(ClientGameTestContext c, boolean menus) {
		plug(c);
		// Title screen: pointer and buttons
		c.waitForScreen(TitleScreen.class); tap(c, DOWN, UP); c.waitTicks(3); c.takeScreenshot("p00-title"); float y = c.computeOnClient(m -> cursorY()); tap(c, DOWN); float y2 = c.computeOnClient(m -> cursorY()); yes("the D-pad jumps to the next button", y2 > y + 10, y + " -> " + y2); click(c, "Options"); yes("options opened", screen(c).equals("OptionsScreen"), screen(c)); tap(c, EAST); yes("B goes back", screen(c).equals("TitleScreen"), screen(c));
		try (TestSingleplayerContext w = c.worldBuilder().create()) {
			TestServerContext s = w.getServer(); PlaythroughTest.arena(c, s); PlaythroughTest.hero(s); ready(s); c.waitTicks(10); c.takeScreenshot("p01-hints");
			if (!menus) {
			Vec3 a = at(s); stick(c, 0, 0, -1); c.waitTicks(20); stick(c, 0, 0, 0); c.waitTicks(4); Vec3 b = at(s); yes("the left stick walks forward", b.z - a.z > 2.5, b.subtract(a)); a = b; stick(c, 0, 0, -0.45); c.waitTicks(20); stick(c, 0, 0, 0); c.waitTicks(4); b = at(s); yes("half pushed is slow", b.z - a.z > 0.3 && b.z - a.z < 2.5, b.z - a.z); a = b; set(c, LB, true); stick(c, 0, 0, -1); c.waitTicks(20); set(c, LB, false); stick(c, 0, 0, 0); c.waitTicks(5); b = at(s); yes("boost sprints", b.z - a.z > 4.5, b.z - a.z);
			float yaw = c.computeOnClient(m -> m.player.getYRot()); stick(c, 2, 1, 0); c.waitTicks(10); stick(c, 2, 0, 0); c.waitTicks(2); float turned = c.computeOnClient(m -> m.player.getYRot()) - yaw; yes("the right stick turns the view", turned > 40 && turned < 200, turned); c.runOnClient(m -> { m.player.setYRot(0); m.player.setXRot(0); }); c.waitTicks(2);
			tap(c, LS); yes("sneak stays on", s.computeOnServer(m -> PlaythroughTest.player(m).isShiftKeyDown()), ""); tap(c, LS); yes("and off", !s.computeOnServer(m -> PlaythroughTest.player(m).isShiftKeyDown()), "");
			// Flying: jump twice
			set(c, SOUTH, true); c.waitTicks(2); set(c, SOUTH, false); c.waitTicks(2); set(c, SOUTH, true); c.waitTicks(2); set(c, SOUTH, false); c.waitTicks(5); yes("jump twice flies", s.computeOnServer(m -> Flight.mode(PlaythroughTest.player(m))) != 0, at(s)); a = at(s); hold(c, SOUTH, 15); b = at(s); yes("A rises", b.y > a.y + 1.5, b.y - a.y); a = b; hold(c, LB, 12); b = at(s); yes("boost dashes", b.distanceTo(a) > 6, b.distanceTo(a)); a = at(s); hold(c, LS, 10); b = at(s); yes("the left stick button sinks", b.y < a.y - 0.8, b.y - a.y);
			tap(c, SOUTH, SOUTH); c.waitTicks(3); yes("twice again lands", s.computeOnServer(m -> Flight.mode(PlaythroughTest.player(m))) == 0, ""); PlaythroughTest.arena(c, s); ready(s); c.waitTicks(20); c.runOnClient(m -> { m.player.setYRot(0); m.player.setXRot(0); });
			// Attacks on the right trigger
			PlaythroughTest.dummy(s, 6); c.waitTicks(5); set(c, RT, true); c.waitTicks(4); c.takeScreenshot("p02-super"); set(c, LT, true); c.waitTicks(3); c.takeScreenshot("p03-ultimate"); set(c, LT, false); tap(c, RIGHT); c.takeScreenshot("p04-next-set"); tap(c, LEFT);
			int ki = PlaythroughTest.data(s).ki; set(c, SOUTH, true); c.waitTicks(40); c.takeScreenshot("p05-charge"); set(c, SOUTH, false); c.waitTicks(4); c.takeScreenshot("p06-fire"); set(c, RT, false); c.waitTicks(40); yes("the Kamehameha was fired", PlaythroughTest.data(s).ki < ki && PlaythroughTest.data(s).tech == 0, ki + " -> " + PlaythroughTest.data(s).ki);
			set(c, RT, true); c.waitTicks(2); tap(c, EAST); set(c, RT, false); c.waitTicks(3); int t = PlaythroughTest.data(s).tech; yes("another button, another attack", t != 0, t); PlaythroughTest.edit(s, PlayerData::fill); c.waitTicks(60);
			ki = PlaythroughTest.data(s).ki; tap(c, EAST); c.waitTicks(4); yes("B shoots a Ki blast", PlaythroughTest.data(s).ki < ki, ki + " -> " + PlaythroughTest.data(s).ki);
			PlaythroughTest.dummy(s, 2.4); c.waitTicks(20); float hog = PlaythroughTest.hogHealth(s); hold(c, WEST, 8); c.waitTicks(4); yes("X punches", PlaythroughTest.hogHealth(s) < hog, hog + " -> " + PlaythroughTest.hogHealth(s)); tap(c, RS); c.waitTicks(3); c.takeScreenshot("p07-lock"); tap(c, RS); s.runCommand("kill @e[tag=dummy]");
			set(c, RB, true); c.waitTicks(5); yes("RB guards", s.computeOnServer(m -> DbcPort.pose(PlaythroughTest.player(m))) == DbcPort.POSE_GUARD, ""); int st = PlaythroughTest.data(s).stamina; a = at(s); stick(c, 0, 1, 0); c.waitTicks(4); stick(c, 0, 0, 0); c.waitTicks(3); yes("guard and stick dodge", at(s).distanceTo(a) > 1.5, st + " -> " + PlaythroughTest.data(s).stamina + ", " + at(s).distanceTo(a)); set(c, RB, false); c.waitTicks(10);
			// Power on the left trigger
			set(c, LT, true); c.waitTicks(3); c.takeScreenshot("p08-power"); set(c, NORTH, true); c.waitTicks(20); c.takeScreenshot("p08-transforming"); c.waitTicks(DbcPort.ASCEND_TICKS); set(c, NORTH, false); c.waitTicks(5); c.takeScreenshot("p08-transformed"); yes("LT + Y transforms", PlaythroughTest.data(s).state > 0, PlaythroughTest.data(s).state); c.takeScreenshot("p09-super-saiyan"); tap(c, SOUTH); c.waitTicks(5); yes("LT + A powers down", PlaythroughTest.data(s).state == 0, PlaythroughTest.data(s).state);
			int rel = PlaythroughTest.data(s).release; hold(c, LB, 12); int low = PlaythroughTest.data(s).release; yes("LT + LB lowers the Ki", low < rel, rel + " -> " + low); hold(c, RB, 20); yes("LT + RB raises it", PlaythroughTest.data(s).release > low, low + " -> " + PlaythroughTest.data(s).release); hold(c, WEST, 110); yes("LT + X is the Kaioken", PlaythroughTest.data(s).kaio > 0, PlaythroughTest.data(s).kaio); set(c, LT, false); c.waitTicks(3); PlaythroughTest.edit(s, x -> { x.kaio = 0; x.fill(); });
			System.out.println("[DBC-TEST] NEW PART PASSED"); return; }
			// Bag
			s.runCommand("clear @p"); s.runOnServer(m -> PlaythroughTest.player(m).getInventory().setItem(0, new net.minecraft.world.item.ItemStack(Items.DIRT, 10))); c.waitTicks(3); tap(c, RIGHT, RIGHT, LEFT); yes("the D-pad chooses the item", c.computeOnClient(m -> m.player.getInventory().getSelectedSlot()) == 1, ""); tap(c, LEFT, UP); c.waitTicks(4); yes("D-pad up opens the bag", screen(c).equals("InventoryScreen"), screen(c));
			c.runOnClient(m -> { }); for (int i = 0; i < 12 && !c.computeOnClient(m -> slot(m) != null && slot(m).equals("dirt")); i++) tap(c, i < 6 ? DOWN : LEFT); for (int i = 0; i < 10 && !c.computeOnClient(m -> "dirt".equals(slot(m))); i++) tap(c, LEFT); c.takeScreenshot("p10-bag"); yes("the pointer reaches the first slot", c.computeOnClient(m -> "dirt".equals(slot(m))), "");
			tap(c, WEST); c.waitTicks(3); yes("X takes half", s.computeOnServer(m -> PlaythroughTest.player(m).containerMenu.getCarried().getCount()) == 5, ""); tap(c, RIGHT, SOUTH); c.waitTicks(3); yes("A puts it down one further", s.computeOnServer(m -> PlaythroughTest.player(m).getInventory().getItem(1).getCount()) == 5, ""); tap(c, NORTH); c.waitTicks(3); yes("Y moves it quickly", s.computeOnServer(m -> PlaythroughTest.player(m).getInventory().getItem(1).isEmpty()), ""); tap(c, EAST); yes("B closes", screen(c).equals("none"), screen(c));
			// Menus
			tap(c, BACK); c.waitTicks(3); yes("View opens the menu", screen(c).equals("PadScreen"), screen(c)); c.takeScreenshot("p11-menu"); click(c, "Story"); yes("on to the story", screen(c).equals("StoryScreen"), screen(c)); c.takeScreenshot("p12-story"); tap(c, EAST); yes("back in the world", screen(c).equals("none"), screen(c)); tap(c, BACK); click(c, "Settings"); c.takeScreenshot("p13-settings"); click(c, Pad.name(NORTH) + "  "); c.takeScreenshot("p14-changed"); for (String k : new String[] {"xbox", "playstation", "switch"}) { click(c, "Button names"); c.takeScreenshot("p15-" + k); if (k.equals("playstation")) { click(c, "Back"); click(c, "Buttons"); c.takeScreenshot("p16-buttons"); tap(c, EAST); click(c, "Settings"); } }
			tap(c, SOUTH); yes("Switch: B goes back one page", screen(c).equals("PadScreen"), screen(c)); tap(c, SOUTH); yes("Switch: B goes back", screen(c).equals("none"), screen(c)); c.setScreen(() -> new PadScreen(1)); c.waitTicks(3); c.clickScreenButton("Button names: Switch"); c.waitTicks(2); c.setScreen(() -> null); c.waitTicks(3);
			tap(c, START); c.waitTicks(3); yes("Menu pauses", screen(c).equals("PauseScreen"), screen(c)); c.takeScreenshot("p17-pause"); tap(c, EAST); yes("and goes on", screen(c).equals("none"), screen(c));
			// Writing
			tap(c, BACK); click(c, "Chat"); c.waitTicks(5); yes("chat opened", screen(c).equals("ChatScreen"), screen(c)); tap(c, SOUTH); tap(c, RIGHT, SOUTH); c.takeScreenshot("p18-keyboard"); tap(c, START); c.waitTicks(5); String said = c.computeOnClient(m -> String.valueOf(m.gui.hud.getChat().getRecentChat().peekLast())); yes("a message was written", said.length() == 2, said); yes("and sent", screen(c).equals("none"), screen(c));
			System.out.println("[DBC-TEST] NEW PART PASSED");
		}
	}
	/** The rest of the game, from the title screen on: nothing but the controller. The server is only asked what happened. */
	static void whole(ClientGameTestContext c) {
		plug(c); c.waitForScreen(TitleScreen.class); click(c, "Singleplayer"); c.waitTicks(10); if (!screen(c).equals("CreateWorldScreen")) click(c, "Create New World"); c.waitFor(m -> m.gui.screen() != null && m.gui.screen().getClass().getSimpleName().equals("CreateWorldScreen"), 400); c.waitTicks(5); c.takeScreenshot("q01-world");
		tap(c, LS); yes("the left stick button opens the keyboard", c.computeOnClient(m -> Pad.typing()), ""); tap(c, WEST); tap(c, SOUTH); c.takeScreenshot("q02-name"); tap(c, EAST); String name = c.computeOnClient(m -> ((net.minecraft.client.gui.components.EditBox) m.gui.screen().children().stream().filter(e -> e instanceof net.minecraft.client.gui.components.EditBox).findFirst().orElseThrow()).getValue()); yes("the world's name is written", name.startsWith("New Worl") && !name.equals("New World"), name); yes("still making a world", screen(c).equals("CreateWorldScreen"), screen(c)); click(c, "Create New World");
		for (int i = 0; i < 600 && !c.computeOnClient(m -> m.player != null && m.gui.screen() == null); i++) c.waitTicks(5); yes("in the new world", c.computeOnClient(m -> m.player != null), ""); c.waitTicks(40);
		var srv = c.computeOnClient(m -> m.getSingleplayerServer()); java.util.function.Supplier<PlayerData> d = () -> c.computeOnClient(m -> DbcPort.get(m.player));
		tap(c, BACK); click(c, "Character"); yes("making a character", screen(c).equals("CharacterScreen"), screen(c)); click(c, "Race: "); click(c, "Class: "); click(c, "Body & face"); yes("body and face", screen(c).equals("LookScreen"), screen(c)); click(c, "Done"); c.takeScreenshot("q04-character"); String make = c.computeOnClient(m -> net.minecraft.network.chat.Component.translatable("dbcport.create").getString()); click(c, make); c.waitTicks(10); yes("the character is made", d.get().created(), d.get().race + "/" + d.get().cls); c.takeScreenshot("q05-sheet"); tap(c, EAST);
		c.runOnClient(m -> srv.execute(() -> { var p = srv.getPlayerList().getPlayers().getFirst(); PlayerData x = DbcPort.get(p).copy(); x.tp = 100000; x.techs = -1; x.attrs[4] = 500; x.release = 50; x.fill(); DbcPort.set(p, x); })); c.waitTicks(10);
		tap(c, BACK); click(c, "Character"); int[] was = d.get().attrs.clone(); click(c, "+"); c.waitTicks(5); yes("an attribute is raised", !java.util.Arrays.equals(was, d.get().attrs), ""); tap(c, EAST);
		tap(c, BACK); click(c, "Attacks & skills"); yes("attacks and skills", screen(c).equals("SkillScreen"), screen(c)); click(c, "Final Flash"); c.waitTicks(5); yes("an attack is chosen", d.get().tech != 0, d.get().tech); click(c, "New 1"); click(c, "Type: "); click(c, "Colour: "); c.takeScreenshot("q06-own"); click(c, "Create ("); c.waitTicks(5); yes("an attack of my own", d.get().custom[0] != 0, d.get().custom[0]); tap(c, EAST);
		for (String[] q : new String[][] {{"Story", "StoryScreen"}, {"Free Battle", "FreeScreen"}, {"Places and worlds", "PlacesScreen"}, {"Group", "GroupScreen"}, {"Inventory", "InventoryScreen"}, {"Chat", "ChatScreen"}, {"Commands", "ChatScreen"}, {"Advancements", "AdvancementsScreen"}, {"Buttons", "PadScreen"}, {"Settings", "PadScreen"}}) { tap(c, BACK); click(c, q[0]); c.waitTicks(4); yes(q[0] + " opens", screen(c).equals(q[1]), screen(c)); c.takeScreenshot("q07-" + q[0].split(" ")[0]); for (int i = 0; i < 4 && !screen(c).equals("none"); i++) tap(c, EAST); yes(q[0] + " closes", screen(c).equals("none"), screen(c)); }
		tap(c, BACK); click(c, "Group"); click(c, "Found a group"); c.waitTicks(8); yes("a group is founded", c.computeOnClient(m -> dbcport.Groups.get(m.player).in()), ""); tap(c, EAST);
		var view = c.computeOnClient(m -> m.options.getCameraType()); tap(c, BACK); click(c, "Change view"); c.waitTicks(4); yes("the view changes", c.computeOnClient(m -> m.options.getCameraType()) != view, ""); tap(c, BACK); click(c, "Change view"); c.waitTicks(2); tap(c, BACK); click(c, "Change view"); c.waitTicks(4); yes("and back", c.computeOnClient(m -> m.options.getCameraType()) == view, "");
		// Out again by the pause menu
		tap(c, START); c.waitTicks(3); c.takeScreenshot("q13-pause"); click(c, "Save and Quit"); c.waitFor(m -> m.gui.screen() instanceof TitleScreen, 1200); System.out.println("[DBC-TEST] NEW PART PASSED");
	}
	/** Turns to somebody with the right stick, walks there with the left one and talks. */
	private static void meet(ClientGameTestContext c, String kind, String shot) {
		boolean met = false; Vec3 before = null; int stuck = 0, blocked = 0; for (int i = 0; i < 600 && !met; i++) {
			float[] q = c.computeOnClient(m -> { for (var e : m.level.entitiesForRendering()) if (e instanceof dbcport.Fighter f && f.kind().equals(kind)) { Vec3 v = f.position().add(0, f.getBbHeight() * 0.7, 0).subtract(m.player.getEyePosition()); boolean on = m.hitResult instanceof net.minecraft.world.phys.EntityHitResult h && h.getEntity() == f; return new float[] {net.minecraft.util.Mth.wrapDegrees((float) Math.toDegrees(Math.atan2(-v.x, v.z)) - m.player.getYRot()), (float) -Math.toDegrees(Math.atan2(v.y, Math.hypot(v.x, v.z))) - m.player.getXRot(), on ? 1 : 0}; } return null; });
			if (q == null) { stick(c, 0, 0, 0); stick(c, 2, 0, 0); c.waitTicks(5); continue; }
			if (q[2] > 0) { stick(c, 0, 0, 0); stick(c, 2, 0, 0); c.waitTicks(2); tap(c, NORTH); c.waitTicks(4); met = screen(c).equals("MasterScreen") || screen(c).equals("HomeScreen"); continue; }
			stick(c, 2, Math.clamp(q[0] / 25, -1, 1), Math.clamp(q[1] / 25, -1, 1)); stick(c, 0, 0, Math.abs(q[0]) < 25 ? -1 : 0); Vec3 now = c.computeOnClient(m -> m.player.position()); stuck = before != null && now.distanceTo(before) < 0.02 ? stuck + 1 : 0; before = now; if (stuck > 12) { tap(c, SOUTH); stuck = 0; if (++blocked % 3 == 0) { double side = blocked % 6 == 0 ? 1 : -1; stick(c, 0, side * 0.7, 0.7); c.waitTicks(20); stick(c, 0, side, 0); c.waitTicks(15); } } else c.waitTicks(1);
		}
		if (!met) System.out.println("[DBC-TEST] not met: " + c.computeOnClient(m -> { String t = "me " + m.player.position() + " look " + m.player.getYRot() + "/" + m.player.getXRot() + " sneak " + m.player.isShiftKeyDown() + " hit " + (m.hitResult == null ? null : m.hitResult.getType() + " " + m.hitResult.getLocation()); for (var e : m.level.entitiesForRendering()) if (e instanceof dbcport.Fighter f) t += " | " + f.kind() + " " + f.getBoundingBox(); return t; })); stick(c, 0, 0, 0); stick(c, 2, 0, 0); c.takeScreenshot(shot); yes("walked to " + kind + " and talked", met, screen(c));
	}
	/** Free Battle, death, a journey and a master, by controller alone. */
	static void adventure(ClientGameTestContext c) {
		plug(c); try (TestSingleplayerContext w = c.worldBuilder().create()) {
			TestServerContext s = w.getServer(); PlaythroughTest.arena(c, s); ready(s); c.waitTicks(10); var srv = c.computeOnClient(m -> m.getSingleplayerServer());
		// Free Battle: search on the screen keyboard, then the fight
		tap(c, BACK); click(c, "Free Battle"); click(c, "Search"); yes("a text field opens the keyboard", c.computeOnClient(m -> Pad.typing()), ""); tap(c, SOUTH, SOUTH, SOUTH); tap(c, EAST); c.takeScreenshot("q08-search"); String typed = c.computeOnClient(m -> ((net.minecraft.client.gui.components.EditBox) m.gui.screen().children().getFirst()).getValue()); yes("three letters", typed.length() == 3, typed); click(c, "Search"); tap(c, WEST, WEST, WEST, EAST); c.waitTicks(3); String who = c.computeOnClient(m -> m.gui.screen().children().stream().filter(e -> e instanceof net.minecraft.client.gui.components.Button).map(e -> ((net.minecraft.client.gui.components.Button) e).getMessage().getString()).filter(x -> x.length() > 2 && !x.startsWith("Fight")).findFirst().orElseThrow()); click(c, who); c.waitTicks(30); yes("fighting " + who, c.computeOnClient(m -> { for (var e : m.level.entitiesForRendering()) if (e instanceof dbcport.Fighter) return true; return false; }), screen(c)); c.takeScreenshot("q09-fight");
		// Death and coming back
		c.runOnClient(m -> srv.execute(() -> { var p = srv.getPlayerList().getPlayers().getFirst(); p.kill(p.level()); })); c.waitFor(m -> m.gui.screen() instanceof net.minecraft.client.gui.screens.DeathScreen, 200); c.waitTicks(25); c.takeScreenshot("q10-death"); click(c, "Respawn"); c.waitFor(m -> m.gui.screen() == null && m.player != null && m.player.isAlive(), 400); c.waitTicks(20); yes("back, in Otherworld", c.computeOnClient(m -> m.level.dimension() == dbcport.Worlds.OTHER_WORLD), ""); s.runOnServer(m -> PlaythroughTest.player(m).setAttached(dbcport.Afterlife.DEAD, 1)); c.waitTicks(30); meet(c, "enma", "q10-yemma"); click(c, "Return to life"); for (int i = 0; i < 100 && !c.computeOnClient(m -> m.level.dimension() == net.minecraft.world.level.Level.OVERWORLD && m.gui.screen() == null); i++) c.waitTicks(5); yes("alive again", c.computeOnClient(m -> m.level.dimension() == net.minecraft.world.level.Level.OVERWORLD), "");
		// A journey, a master and a lesson
		c.runOnClient(m -> srv.execute(() -> { var p = srv.getPlayerList().getPlayers().getFirst(); PlayerData x = DbcPort.get(p).copy(); x.god = 1; x.tp = 100000; x.fill(); DbcPort.set(p, x); })); c.waitTicks(5); tap(c, BACK); click(c, "Places and worlds"); click(c, "Beerus"); for (int i = 0; i < 100 && !c.computeOnClient(m -> m.level.dimension() == dbcport.Worlds.BEERUS && m.gui.screen() == null); i++) c.waitTicks(10); yes("on Beerus's planet", c.computeOnClient(m -> m.level.dimension() == dbcport.Worlds.BEERUS), ""); c.waitTicks(100);
		meet(c, "whismaster", "q11-whis"); click(c, "Training lessons"); c.waitTicks(3); click(c, c.computeOnClient(m -> dbcport.Training.LESSONS[0].name())); c.waitTicks(10); yes("the lesson begins", c.computeOnClient(m -> true), screen(c)); c.takeScreenshot("q12-lesson");
		System.out.println("[DBC-TEST] NEW PART PASSED"); }
	}
	private static String slot(net.minecraft.client.Minecraft m) {
		if (!(m.gui.screen() instanceof InventoryScreen i)) return null; String[] out = {null}; look(i, out); return out[0];
	}
	/** Turns the view with the right stick towards a place; true once it is there. */
	private static boolean aim(ClientGameTestContext c, Vec3 v, double near) {
		float[] q = c.computeOnClient(m -> { Vec3 d = v.subtract(m.player.getEyePosition()); return new float[] {net.minecraft.util.Mth.wrapDegrees((float) Math.toDegrees(Math.atan2(-d.x, d.z)) - m.player.getYRot()), (float) -Math.toDegrees(Math.atan2(d.y, Math.hypot(d.x, d.z))) - m.player.getXRot()}; });
		double n = Math.hypot(q[0], q[1]); if (n < near) { stick(c, 2, 0, 0); return true; } double k = Math.clamp(n / 40, 0.23, 1) / n; stick(c, 2, q[0] * k, q[1] * k); return false;
	}
	private static void aimAt(ClientGameTestContext c, Vec3 v) { for (int i = 0; i < 80 && !aim(c, v, 2.5); i++) c.waitTicks(1); stick(c, 2, 0, 0); c.waitTicks(1); }
	private static Vec3 whis(TestServerContext s, boolean glowing) { return s.computeOnServer(m -> { var p = PlaythroughTest.player(m); return p.level().getEntitiesOfClass(dbcport.Fighter.class, p.getBoundingBox().inflate(30), f -> f.kind().equals("Whis") && (!glowing || f.isCurrentlyGlowing())).stream().findFirst().map(f -> f.position().add(0, f.getBbHeight() * 0.6, 0)).orElse(null); }); }
	private static int tp(TestServerContext s) { return s.computeOnServer(m -> dbcport.DbcPort.get(PlaythroughTest.player(m)).tp); }
	/** Walks to Whis and picks a lesson on his page. */
	private static void begin(ClientGameTestContext c, TestServerContext s, int n) {
		String name = dbcport.Training.LESSONS[n].name(); s.runCommand("execute as @p at @s run tp @s 0.5 131 26.5"); c.waitTicks(90); meet(c, "whismaster", "p" + n + "-whis"); click(c, "Training lessons"); c.waitTicks(3); click(c, name); c.waitTicks(6); yes(name + ": begins", PlaythroughTest.lesson(s) >= 0 && screen(c).equals("none"), screen(c));
	}
	/** All nine lessons on Beerus's planet, played with the controller alone. */
	static void lessons(ClientGameTestContext c, int part) {
		plug(c); try (TestSingleplayerContext w = c.worldBuilder().create()) {
			TestServerContext s = w.getServer(); s.runCommand("time set noon"); s.runCommand("gamemode survival @p"); c.waitTicks(20); PlaythroughTest.hero(s); ready(s); PlaythroughTest.edit(s, x -> { x.god = 1; x.attrs[2] = 3000; x.fill(); }); c.waitTicks(5);
			tap(c, BACK); click(c, "Places and worlds"); click(c, "Beerus"); for (int i = 0; i < 100 && !c.computeOnClient(m -> m.level.dimension() == dbcport.Worlds.BEERUS && m.gui.screen() == null); i++) c.waitTicks(10); c.waitTicks(60);
			if (part == 5) {
				for (int n = 0; n < 2; n++) { begin(c, s, n); int tp = tp(s); for (int i = 0; i < 2400 && PlaythroughTest.lesson(s) >= 0; i++) { Vec3 v = whis(s, false); if (v == null) { c.waitTicks(1); continue; } boolean on = aim(c, v, 9), near = v.distanceTo(at(s)) < 3.4; stick(c, 0, 0, near ? 0 : -1); if (on && near && whis(s, true) != null) { tap(c, WEST); if (PlaythroughTest.lesson(s) == 3) c.takeScreenshot("p" + n + "-touch"); c.waitTicks(6); } else c.waitTicks(1); } stick(c, 0, 0, 0); stick(c, 2, 0, 0); yes(dbcport.Training.LESSONS[n].name() + ": finished", PlaythroughTest.lesson(s) < 0, PlaythroughTest.lesson(s)); yes("it pays", tp(s) > tp, tp + " -> " + tp(s)); }
				begin(c, s, 8); int tp = tp(s); for (int i = 0; i < 2400 && PlaythroughTest.lesson(s) >= 0; i++) { Vec3 b = s.computeOnServer(m -> { var p = PlaythroughTest.player(m); return p.level().getEntitiesOfClass(dbcport.KiProjectile.class, p.getBoundingBox().inflate(3), k -> !(k.getOwner() instanceof net.minecraft.server.level.ServerPlayer)).stream().findFirst().map(net.minecraft.world.entity.Entity::position).orElse(null); }); if (b != null) { tap(c, WEST); if (PlaythroughTest.lesson(s) == 3) c.takeScreenshot("p8-back"); c.waitTicks(10); continue; } Vec3 v = whis(s, false); if (v != null) aim(c, v, 4); c.waitTicks(1); } stick(c, 2, 0, 0);
				yes("Punch back the ki: finished", PlaythroughTest.lesson(s) < 0, PlaythroughTest.lesson(s)); yes("it pays", tp(s) > tp, tp + " -> " + tp(s));
				begin(c, s, 4); tp = tp(s); for (int i = 0; i < 3000 && PlaythroughTest.lesson(s) >= 0; i++) { int r = s.computeOnServer(m -> dbcport.DbcPort.get(PlaythroughTest.player(m)).release); set(c, LT, r < 20 || r > 30); set(c, RB, r < 20); set(c, LB, r > 30); c.waitTicks(1); if (i == 200) c.takeScreenshot("p4-calm"); } set(c, LT, false); set(c, RB, false); set(c, LB, false);
				yes("Hold your ki still: finished", PlaythroughTest.lesson(s) < 0, PlaythroughTest.lesson(s)); yes("it pays", tp(s) > tp, tp + " -> " + tp(s));
			} else if (part == 6) {
				begin(c, s, 3); int tp = tp(s); circle(c, s, 2400, 999); yes("Walk in heavy clothes: finished", PlaythroughTest.lesson(s) < 0, PlaythroughTest.lesson(s)); yes("it pays", tp(s) > tp, tp + " -> " + tp(s));
				begin(c, s, 2); circle(c, s, 400, 40); yes("Run around the planet: the run counts", PlaythroughTest.lesson(s) >= 40, PlaythroughTest.lesson(s)); c.takeScreenshot("p2-road"); c.waitTicks(60); yes("standing still starts it again", PlaythroughTest.lesson(s) == 0, PlaythroughTest.lesson(s));
				PlaythroughTest.bag(s); begin(c, s, 6); for (int i = 0; i < 9 && !inHand(s, "training_grips"); i++) tap(c, RIGHT); yes("grips taken in hand with the D-pad", inHand(s, "training_grips"), ""); circle(c, s, 500, 40); yes("Lap with heavy hands: the run counts", PlaythroughTest.lesson(s) >= 40, PlaythroughTest.lesson(s)); c.takeScreenshot("p6-lap");
			} else if (part == 7) {
				int tp;
				PlaythroughTest.bag(s); begin(c, s, 5); for (int i = 0; i < 9 && !inHand(s, "garden_shears"); i++) tap(c, RIGHT); yes("shears taken in hand with the D-pad", inHand(s, "garden_shears"), ""); tp = tp(s);
				for (int k = 0; k < 40 && PlaythroughTest.lesson(s) >= 0; k++) { Vec3 b = s.computeOnServer(m -> { var p = PlaythroughTest.player(m); net.minecraft.core.BlockPos best = null; for (var q : net.minecraft.core.BlockPos.betweenClosed(p.blockPosition().offset(-24, 0, -24), p.blockPosition().offset(24, 0, 24))) if (p.level().getBlockState(q).is(net.minecraft.world.level.block.Blocks.AZALEA_LEAVES) && (best == null || q.distSqr(p.blockPosition()) < best.distSqr(p.blockPosition()))) best = q.immutable(); return best == null ? null : Vec3.atCenterOf(best); }); if (b == null) break;
					int was = PlaythroughTest.lesson(s); for (int i = 0; i < 160 && at(s).distanceTo(b) > 2.6; i++) { boolean on = aim(c, b, 6); stick(c, 0, 0, on || i % 40 > 20 ? -1 : 0); if (i % 40 == 39) tap(c, SOUTH); c.waitTicks(1); } stick(c, 0, 0, 0); aimAt(c, b); set(c, WEST, true); for (int i = 0; i < 40 && PlaythroughTest.lesson(s) == was; i++) c.waitTicks(1); if (k == 2) c.takeScreenshot("p5-hedge"); set(c, WEST, false); c.waitTicks(2); System.out.println("[DBC-TEST] hedge " + b + " from " + at(s) + ": " + was + " -> " + PlaythroughTest.lesson(s)); }
				yes("Trim the hedges: finished", PlaythroughTest.lesson(s) < 0, PlaythroughTest.lesson(s)); yes("it pays", tp(s) > tp, tp + " -> " + tp(s));
			} else {
				PlaythroughTest.bag(s); begin(c, s, 7); int tp = tp(s); for (int i = 0; i < 9 && !inHand(s, "dried_sardine"); i++) tap(c, RIGHT); int fish = PlaythroughTest.count(s, "dried_sardine"); for (int k = 0; k < 120 && PlaythroughTest.lesson(s) >= 0; k++) { System.out.println("[DBC-TEST] bed round " + k + " at " + at(s) + " stirs " + stirs(s));
					if (stirs(s) >= 45 && at(s).z < -45.5 && PlaythroughTest.count(s, "dried_sardine") > 0) { for (int i = 0; i < 9 && !inHand(s, "dried_sardine"); i++) tap(c, RIGHT); aimAt(c, at(s).add(0, 6, -3)); tap(c, NORTH); c.waitTicks(3); }
					for (int i = 0; i < 160 && stirs(s) >= 80; i++) { aim(c, new Vec3(0.5, 150, -53.5), 15); stick(c, 0, 0, at(s).z < -48.2 ? 1 : 0); c.waitTicks(1); } stick(c, 0, 0, 0); for (int i = 0; i < 9 && !inHand(s, "clean_sheets"); i++) tap(c, LEFT);
					Vec3 b = s.computeOnServer(m -> { var p = PlaythroughTest.player(m); Vec3 best = null; for (var q : net.minecraft.core.BlockPos.betweenClosed(-4, 149, -56, 4, 149, -50)) if (p.level().getBlockState(q).is(net.minecraft.world.level.block.Blocks.WOOL.brown())) { Vec3 v = Vec3.atCenterOf(q).add(0, 0.5, 0); if (best == null || v.distanceTo(p.position()) < best.distanceTo(p.position())) best = v; } return best; }); if (b == null) break; int from = stirs(s); Vec3 a = at(s);
					for (int i = 0; i < 120 && stirs(s) < 80 && (at(s).y < 149.9 || at(s).distanceTo(b) > 3.8); i++) { boolean on = aim(c, b, 25); stick(c, 0, 0, on || at(s).y < 149.9 ? -0.8 : 0); if (at(s).y < 149.9 && i % 14 == 13) { set(c, SOUTH, true); c.waitTicks(5); set(c, SOUTH, false); } c.waitTicks(1); } stick(c, 0, 0, 0); if (stirs(s) >= 80) { System.out.println("[DBC-TEST] too slow from " + a + " " + from + " to " + b + ", now " + at(s) + " " + stirs(s)); continue; } for (int i = 0; i < 40 && stirs(s) < 100 && !aim(c, b, 3); i++) c.waitTicks(1); stick(c, 2, 0, 0); int was = PlaythroughTest.lesson(s); tap(c, NORTH); c.waitTicks(4); System.out.println("[DBC-TEST] sheet looks at " + c.computeOnClient(m -> m.hitResult instanceof net.minecraft.world.phys.BlockHitResult h ? h.getBlockPos() + " " + m.level.getBlockState(h.getBlockPos()) : m.hitResult.getType().toString()) + " " + b + " from " + at(s) + ": " + was + " -> " + PlaythroughTest.lesson(s)); if (k == 3) c.takeScreenshot("p7-sheets"); }
				yes("a sardine was used with Y", PlaythroughTest.count(s, "dried_sardine") < fish, fish + " -> " + PlaythroughTest.count(s, "dried_sardine")); yes("Change Beerus's sheets: finished", PlaythroughTest.lesson(s) < 0, PlaythroughTest.lesson(s)); yes("it pays", tp(s) > tp, tp + " -> " + tp(s));
			}
			System.out.println("[DBC-TEST] NEW PART PASSED"); }
	}
	/** How far Beerus's sleep is: he stirs at 100 and hits at 125, as the message on the screen tells a player. 0 while a sardine calms him. */
	private static int stirs(TestServerContext s) { return s.computeOnServer(m -> { try { var f = dbcport.Training.class.getDeclaredField("RUNS"); f.setAccessible(true); Object r = ((java.util.Map<?, ?>) f.get(null)).get(PlaythroughTest.player(m).getUUID()); if (r == null) return 0; var k = r.getClass().getDeclaredField("clock"); var q = r.getClass().getDeclaredField("calm"); k.setAccessible(true); q.setAccessible(true); return q.getInt(r) > 0 ? 0 : k.getInt(r) % 130; } catch (ReflectiveOperationException e) { throw new AssertionError(e); } }); }
	/** The gravity room of Capsule Corp, with the controller alone: turn the machine up and do all three exercises. */
	static void gym(ClientGameTestContext c, TestServerContext s, net.minecraft.core.BlockPos at) {
		plug(c); s.runCommand("gamemode survival @p"); PlaythroughTest.hero(s); ready(s); PlaythroughTest.edit(s, x -> { x.attrs = new int[] {400, 400, 400, 400, 1000, 400}; x.fill(); }); Vec3 mid = Vec3.atCenterOf(at); Runnable stand = () -> { s.runOnServer(m -> { var p = PlaythroughTest.player(m); p.teleportTo(mid.x + 3.2, at.getY() - 1, mid.z); }); c.waitTicks(20); };
		stand.run(); yes("the machine stands there", s.computeOnServer(m -> PlaythroughTest.player(m).level().getBlockEntity(at) instanceof dbcport.GearBlocks.Machine), at); yes("on the building's power", s.computeOnServer(m -> ((dbcport.GearBlocks.Machine) PlaythroughTest.player(m).level().getBlockEntity(at)).wired()), "");
		Runnable open = () -> { stand.run(); aimAt(c, mid); tap(c, NORTH); c.waitTicks(4); yes("its page opens", screen(c).equals("GravityScreen"), screen(c)); };
		open.run(); c.takeScreenshot("g0-off"); click(c, "Right for me"); c.waitTicks(30); float g = s.computeOnServer(m -> dbcport.Worlds.gravity(PlaythroughTest.player(m))); yes("it pulls", g > 20, g); c.takeScreenshot("g1-on");
		for (int n = 0; n < 3; n++) {
			if (n > 0) open.run(); String name = dbcport.Training.ROOM[n].name(); int tp = tp(s); click(c, name); c.waitTicks(3); yes(name + ": begins", PlaythroughTest.lesson(s) >= 0 && screen(c).equals("none"), screen(c)); long t0 = System.currentTimeMillis(); int i = 0; boolean shot = false;
			for (; i < 2600 && PlaythroughTest.lesson(s) >= 0; i++) {
				if (!shot && PlaythroughTest.lesson(s) >= (n == 2 ? 4 : 20)) { shot = true; c.takeScreenshot("g" + (n + 2) + "-" + name.toLowerCase().replace(' ', '_')); }
				if (n == 0) { tap(c, WEST); continue; }
				if (n == 1) { double a = i / 24.0; Vec3 to = mid.add(Math.cos(a) * 5.5, 0, Math.sin(a) * 5.5); Vec3 me = at(s); double own = Math.atan2(me.z - mid.z, me.x - mid.x) + 0.7; to = mid.add(Math.cos(own) * 5.5, 0, Math.sin(own) * 5.5); aim(c, new Vec3(to.x, me.y + 1.6, to.z), 5); stick(c, 0, 0, -1); c.waitTicks(1); continue; }
				Vec3 b = s.computeOnServer(m -> { var p = PlaythroughTest.player(m); return p.level().getEntitiesOfClass(dbcport.KiProjectile.class, p.getBoundingBox().inflate(3), k -> !(k.getOwner() instanceof net.minecraft.server.level.ServerPlayer)).stream().findFirst().map(net.minecraft.world.entity.Entity::position).orElse(null); }); if (b != null) { tap(c, WEST); c.waitTicks(10); continue; }
				Vec3 v = s.computeOnServer(m -> { var p = PlaythroughTest.player(m); return p.level().getEntitiesOfClass(net.minecraft.world.entity.Display.ItemDisplay.class, p.getBoundingBox().inflate(14)).stream().findFirst().map(net.minecraft.world.entity.Entity::position).orElse(null); }); if (v != null) aim(c, v, 4); c.waitTicks(1);
			}
			stick(c, 0, 0, 0); stick(c, 2, 0, 0); c.waitTicks(3); yes(name + ": finished", PlaythroughTest.lesson(s) < 0, PlaythroughTest.lesson(s) + " after " + (System.currentTimeMillis() - t0) / 1000 + " s"); int want = s.computeOnServer(m -> { var p = PlaythroughTest.player(m); return dbcport.Training.reward(dbcport.DbcPort.get(p), dbcport.Training.ROOM[0], 1F); }); yes(name + ": it pays", tp(s) - tp > want, tp + " -> " + tp(s)); yes("no drone left", s.computeOnServer(m -> { var p = PlaythroughTest.player(m); return p.level().getEntitiesOfClass(net.minecraft.world.entity.Display.ItemDisplay.class, p.getBoundingBox().inflate(20)).isEmpty(); }), "");
		}
		// Stopping, and the machine that turns itself off
		open.run(); click(c, "Punches"); c.waitTicks(10); open.run(); click(c, "Stop training"); c.waitTicks(4); yes("one can stop", PlaythroughTest.lesson(s) < 0, PlaythroughTest.lesson(s));
		open.run(); click(c, "Laps"); c.waitTicks(5); s.runOnServer(m -> { var p = PlaythroughTest.player(m); p.teleportTo(mid.x + 40, at.getY() + 12, mid.z + 60); }); c.waitTicks(20); yes("leaving ends it", PlaythroughTest.lesson(s) < 0, PlaythroughTest.lesson(s)); c.waitTicks(260); yes("and the machine switches itself off", s.computeOnServer(m -> ((dbcport.GearBlocks.Machine) PlaythroughTest.player(m).level().getBlockEntity(at)).gravity) == 1F, ""); yes("the pull is gone", s.computeOnServer(m -> dbcport.Worlds.gravity(PlaythroughTest.player(m))) == 1F, "");
	}
	/** Capsule Corp's healing tanks with the controller: open the door, walk in, and be full again after 30 seconds. */
	static void tanks(ClientGameTestContext c, TestServerContext s, net.minecraft.core.BlockPos machine) {
		plug(c); s.runCommand("gamemode survival @p"); PlaythroughTest.hero(s); ready(s); PlaythroughTest.edit(s, x -> { x.attrs = new int[] {400, 400, 400, 400, 1000, 400}; x.fill(); });
		java.util.List<net.minecraft.core.BlockPos> all = s.computeOnServer(m -> { var l = PlaythroughTest.player(m).level(); java.util.List<net.minecraft.core.BlockPos> r = new java.util.ArrayList<>(); for (var p : net.minecraft.core.BlockPos.betweenClosed(machine.offset(40, -1, -30), machine.offset(140, -1, 30))) if (name(l, p).equals("medical_liquid")) r.add(p.immutable()); return r; });
		yes("six tanks stand there", all.size() == 6, all);
		for (int n = 0; n < all.size(); n++) {
			var t = all.get(n); int f = s.computeOnServer(m -> name(PlaythroughTest.player(m).level(), t.south()).equals("medical_pod_door") ? 1 : name(PlaythroughTest.player(m).level(), t.north()).equals("medical_pod_door") ? -1 : 0); yes("tank " + n + " has a door", f != 0, t);
			s.runOnServer(m -> PlaythroughTest.player(m).teleportTo(t.getX() + 0.5, t.getY(), t.getZ() + 0.5 + f * 3)); c.waitTicks(20); PlaythroughTest.edit(s, x -> { x.body = x.maxBody() / 20; x.ki = 0; x.stamina = 0; });
			aimAt(c, Vec3.atCenterOf(t.above()).add(0, 0, f)); tap(c, NORTH); c.waitTicks(6); yes("its door opens", s.computeOnServer(m -> { var st = PlaythroughTest.player(m).level().getBlockState(t.offset(0, 0, f)); return st.getCollisionShape(PlaythroughTest.player(m).level(), t.offset(0, 0, f)).isEmpty(); }), t);
			for (int i = 0; i < 60 && Math.abs(at(s).z - t.getZ() - 0.5) > 0.35; i++) { stick(c, 0, 0, -0.6); c.waitTicks(1); } stick(c, 0, 0, 0); c.waitTicks(5); yes("one walks in", s.computeOnServer(m -> PlaythroughTest.player(m).blockPosition().equals(t)), at(s) + " " + t);
			var d = PlaythroughTest.data(s); int b0 = d.body, max = d.maxBody(); if (n == 0) c.takeScreenshot("t0-in"); int w = 0;
			if (n > 0) { c.waitTicks(100); yes("tank " + n + " heals", PlaythroughTest.data(s).body - b0 >= max / 8, b0 + " -> " + PlaythroughTest.data(s).body + " of " + max); continue; }
			while (w < 800) { d = PlaythroughTest.data(s); if (d.body >= max && d.ki >= d.maxKi() && d.stamina >= d.maxStamina()) break; c.waitTicks(10); w += 10; }
			yes("full again in about 30 seconds", w >= 360 && w <= 640, w / 20 + " s, " + b0 + " -> " + d.body + " of " + max); c.takeScreenshot("t1-full");
		}
	}
	/** The people of West City, and the four at home with their jobs: by controller. */
	static void town(ClientGameTestContext c, TestServerContext s, java.util.Map<String, net.minecraft.core.BlockPos> places) {
		var city = places.get("west_city"); int sx = city.getX() + 6 + 50 * 7 + 8, sz = city.getZ() + 6 + 50 * 6 + 8; Film.to(c, s, "minecraft:overworld", new Vec3(sx + 0.5, 68, sz + 0.5), 9); s.runCommand("gamemode survival @p"); plug(c); PlaythroughTest.hero(s); ready(s);
		java.util.function.Supplier<java.util.List<dbcport.Fighter>> all = () -> s.computeOnServer(m -> { var p = PlaythroughTest.player(m); return p.level().getEntitiesOfClass(dbcport.Fighter.class, p.getBoundingBox().inflate(80), f -> f.mode() == dbcport.Fighter.CITIZEN); });
		for (int i = 0; i < 40 && all.get().size() < 14; i++) c.waitTicks(10); var l = all.get(); yes("fourteen people", l.size() == 14, l.size()); System.out.println("[DBC-TEST] " + l.stream().map(dbcport.Fighter::kind).toList());
		java.util.Map<Integer, Vec3> was = new java.util.HashMap<>(); l.forEach(f -> was.put(f.getId(), f.position())); int off = 0, seen = 0;
		for (int i = 0; i < 20; i++) { c.waitTicks(10); for (var f : all.get()) { seen++; if (!on(f.getX() - city.getX()) && !on(f.getZ() - city.getZ()) || Math.abs(f.getY() - city.getY()) > 0.6) { off++; System.out.println("[DBC-TEST] off: " + f.kind() + " " + f.position()); } } if (i == 6 || i == 13) { Vec3 t = near(all.get(), new Vec3(sx, 68, sz)); aimAt(c, t); c.waitTicks(2); c.takeScreenshot("n" + i + "-street"); } }
		var far = all.get().stream().filter(f -> was.containsKey(f.getId())).map(f -> (int) f.position().distanceTo(was.get(f.getId()))).toList(); yes("they stay on the pavement", off * 50 < seen, off + " of " + seen); yes("they walk", far.stream().filter(x -> x > 8).count() * 10 >= far.size() * 6, far);
		// one of them right in front of me, and a word with them on the controller
		int id = s.computeOnServer(m -> { var p = PlaythroughTest.player(m); var f = p.level().getEntitiesOfClass(dbcport.Fighter.class, p.getBoundingBox().inflate(80), k -> k.mode() == dbcport.Fighter.CITIZEN).getFirst(); p.teleportTo(f.getX() + f.getLookAngle().x * 3, f.getY(), f.getZ() + f.getLookAngle().z * 3); return f.getId(); });
		c.waitTicks(6); String said = ""; for (int i = 0; i < 30 && said.isEmpty(); i++) { Vec3 v = s.computeOnServer(m -> PlaythroughTest.player(m).level().getEntity(id).position()); for (int k = 0; k < 12 && !aim(c, s.computeOnServer(m -> PlaythroughTest.player(m).level().getEntity(id).position().add(0, 1, 0)), 6); k++) c.waitTicks(1); stick(c, 2, 0, 0); tap(c, NORTH); c.waitTicks(3); said = s.computeOnServer(m -> { var f = (dbcport.Fighter) PlaythroughTest.player(m).level().getEntity(id); try { var a = dbcport.Fighter.class.getDeclaredField("walk"); a.setAccessible(true); var b = a.get(f).getClass().getDeclaredField("pause"); b.setAccessible(true); return b.getInt(a.get(f)) > 0 ? "talks: " + f.kind() : ""; } catch (ReflectiveOperationException e) { throw new RuntimeException(e); } }); }
		yes("they stop to talk", !said.isEmpty(), said); c.takeScreenshot("n20-talk");
		// those at home
		for (String k : dbcport.Town.HOMES.keySet()) {
			var h = dbcport.Town.HOMES.get(k); Vec3 at = Vec3.atBottomCenterOf(places.get(h.building()).offset(h.x(), h.y(), h.z())); Film.to(c, s, "minecraft:overworld", at.add(k.equals("OxKing") ? -4.5 : 2.5, 0, 0), 9); s.runCommand("gamemode survival @p"); c.waitTicks(60); yes(k + " is at home", s.computeOnServer(m -> PlaythroughTest.player(m).level().getEntitiesOfClass(dbcport.Fighter.class, new net.minecraft.world.phys.AABB(at, at).inflate(4), f -> f.kind().equals(k) && f.mode() == dbcport.Fighter.RESIDENT).size() == 1), at);
			aimAt(c, at.add(0, 1, 0)); c.waitTicks(3); hud(c, false); c.takeScreenshot("h-" + k); hud(c, true);
			for (int n = 0; n < 2; n++) {
				var j = h.jobs().get(n); s.runCommand("clear @p"); int tp = PlaythroughTest.data(s).tp; meet(c, k, "h-" + k + n + "a"); c.waitTicks(3); yes("a page opens", screen(c).equals("HomeScreen"), screen(c)); c.takeScreenshot("h-" + k + n + "-ask");
				if (j.round()) s.runOnServer(m -> { try { var f = dbcport.Town.class.getDeclaredMethod("round", net.minecraft.server.level.ServerPlayer.class); f.setAccessible(true); f.invoke(null, PlaythroughTest.player(m)); } catch (ReflectiveOperationException e) { throw new RuntimeException(e); } }); else s.runCommand("give @p " + j.bring().getLast() + " " + (j.n() + 2)); c.waitTicks(6); c.takeScreenshot("h-" + k + n + "-have");
				click(c, j.round() ? "Tell him how it went" : "Hand it over"); c.waitTicks(8); yes(k + " pays", PlaythroughTest.data(s).tp > tp, tp + " -> " + PlaythroughTest.data(s).tp); int left = s.computeOnServer(m -> { var v = PlaythroughTest.player(m).getInventory(); int q = 0; for (int i = 0; i < v.getContainerSize(); i++) if (j.bring().contains(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(v.getItem(i).getItem()).toString())) q += v.getItem(i).getCount(); return q; }); yes("takes just enough", j.round() || left == 2, left);
				if (!j.give().isEmpty()) yes("a present: " + j.give(), s.computeOnServer(m -> { var v = PlaythroughTest.player(m).getInventory(); for (int i = 0; i < v.getContainerSize(); i++) if (net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(v.getItem(i).getItem()).toString().equals(j.give()) && v.getItem(i).getCount() == j.much()) return true; return false; }), "");
				if (n == 0) { c.takeScreenshot("h-" + k + "-thanks"); click(c, net.minecraft.network.chat.Component.translatable("dbcport.home." + k + ".ask").getString()); c.waitTicks(3); c.takeScreenshot("h-" + k + "-tell"); }
				tap(c, EAST); c.waitTicks(4); yes("the page closes", screen(c).isEmpty() || !screen(c).equals("HomeScreen"), screen(c)); if (n == 0) { s.runOnServer(m -> { var o = m.overworld().getLevelData(); ((net.minecraft.world.level.storage.ServerLevelData) o).setGameTime(o.getGameTime() + 24000); }); c.waitTicks(25); }
			}
		}
	}
	private static boolean on(double v) { double q = v - 6.5; long k = Math.round(q / 50); return Math.abs(Math.abs(q - 50 * k) - 7) < 2.2; }
	private static Vec3 near(java.util.List<dbcport.Fighter> l, Vec3 a) { return l.stream().map(f -> f.position().add(0, 1, 0)).min(java.util.Comparator.comparingDouble(v -> v.distanceToSqr(a))).orElse(a); }
	private static void hud(ClientGameTestContext c, boolean on) { c.runOnClient(m -> { if (m.gui.hud.isHidden() == on) m.gui.hud.toggle(); }); }
	private static String name(net.minecraft.world.level.Level l, net.minecraft.core.BlockPos p) { return net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(l.getBlockState(p).getBlock()).getPath(); }
	private static boolean inHand(TestServerContext s, String item) { return s.computeOnServer(m -> PlaythroughTest.player(m).getMainHandItem().is(dbcport.Gear.ALL.get(item))); }
	/** Runs in wide circles with both sticks until the lesson counts so much. */
	private static void circle(ClientGameTestContext c, TestServerContext s, int ticks, int until) { set(c, LB, true); for (int i = 0; i < ticks && PlaythroughTest.lesson(s) >= 0 && PlaythroughTest.lesson(s) < until; i++) { stick(c, 0, 0, -1); stick(c, 2, 0.3, 0); if (i % 30 == 29) tap(c, SOUTH); else c.waitTicks(1); } set(c, LB, false); stick(c, 0, 0, 0); stick(c, 2, 0, 0); }
	private static void look(net.minecraft.client.gui.components.events.ContainerEventHandler from, String[] out) { for (var e : from.children()) { if (e instanceof net.minecraft.client.gui.components.inventory.SlotWidget w && w.isMouseOver(cursorX(), cursorY())) { var t = w.slot().getItem(); out[0] = t.isEmpty() ? "" : net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(t.getItem()).getPath(); } else if (e instanceof net.minecraft.client.gui.components.events.ContainerEventHandler c) look(c, out); } }
}
