package dbcport.test;

import com.mojang.blaze3d.platform.InputConstants;
import dbcport.Clash;
import dbcport.DbcPort;
import dbcport.Fighter;
import dbcport.KiProjectile;
import dbcport.PlayerData;
import dbcport.StoryAccess;
import dbcport.client.DbcPortClient;
import dbcport.client.Pad;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.world.phys.Vec3;

/** Two attacks that meet: played with the keys alone, with the mouse alone and with a controller alone. */
final class ClashTest {
	private static void yes(String what, boolean ok, Object seen) { if (!ok) throw new AssertionError(what + " (saw " + seen + ")"); System.out.println("[DBC-TEST] ok: " + what + " (" + seen + ")"); }
	private static double share(TestServerContext s) { return s.computeOnServer(m -> Clash.progress(PlaythroughTest.player(m))); }
	private static int body(TestServerContext s) { return s.computeOnServer(m -> DbcPort.get(PlaythroughTest.player(m)).body); }
	private static int shots(TestServerContext s) { return s.computeOnServer(m -> { var p = PlaythroughTest.player(m); return p.level().getEntitiesOfClass(KiProjectile.class, p.getBoundingBox().inflate(80)).size(); }); }
	private static Fighter foe(ClientGameTestContext c, TestServerContext s) {
		for (int i = 0; i < 100 && shots(s) > 0; i++) c.waitTicks(2); c.waitTicks(15); s.runOnServer(m -> DbcPort.rested(PlaythroughTest.player(m))); s.runCommand("effect clear @p"); s.runCommand("tp @p 1000.5 200 1000.5 0 0"); PlaythroughTest.edit(s, x -> { x.attrs = new int[] {100, 100, 100, 100, 10, 100}; x.tech = 0; x.release = 50; x.fill(); });
		Fighter f = s.computeOnServer(m -> { var p = PlaythroughTest.player(m); StoryAccess.clear(p); Fighter q = Fighter.spawn(p, "Vegeta", new Vec3(1000.5, 200, 1020.5)); q.setup(Fighter.ENEMY, Fighter.FREE, 20000, 40, new dbcport.Story.Step("free", "Vegeta", 1, 20000, 40, null, null, java.util.List.of(), false, 0, null)); return q; });
		c.waitTicks(3); c.getInput().lookAt(0F, 0F); c.waitTicks(3); return f;
	}
	/** Charges and fires with the real key, or the real trigger and button. */
	private static void fire(ClientGameTestContext c, TestServerContext s, boolean pad, Fighter f) {
		Runnable back = () -> { s.runOnServer(m -> { f.setPos(1000.5, 200, 1020.5); f.setDeltaMovement(Vec3.ZERO); }); s.runCommand("tp @p 1000.5 200 1000.5 0 0"); };
		if (pad) { PadTest.set(c, Pad.RT, true); c.waitTicks(3); PadTest.set(c, Pad.SOUTH, true); c.waitTicks(43); back.run(); c.waitTicks(2); PadTest.set(c, Pad.SOUTH, false); c.waitTicks(1); PadTest.set(c, Pad.RT, false); } else { c.getInput().holdKey(DbcPortClient.WAVE); c.waitTicks(43); back.run(); c.waitTicks(2); c.getInput().releaseKey(DbcPortClient.WAVE); }
	}
	private static boolean locked(ClientGameTestContext c, TestServerContext s) { for (int i = 0; i < 40; i++) { if (share(s) >= 0) return true; c.waitTicks(1); } return false; }
	static void run(ClientGameTestContext c, String part) { boolean second = part.equals("clash2"), third = part.equals("clash3");
		PadTest.plug(c); try (TestSingleplayerContext w = c.worldBuilder().create()) {
			TestServerContext s = w.getServer(); PlaythroughTest.arena(c, s); c.runOnClient(m -> m.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK)); s.runCommand("fill 990 199 990 1010 199 1060 minecraft:smooth_stone");
			if (part.equals("clash4")) {
			// Everyone uses their arms: charging and letting go, side by side
			s.runOnServer(m -> StoryAccess.clear(PlaythroughTest.player(m))); s.runCommand("tp @p 1000.5 200 1000.5 0 0"); String[] who = {"Krillin", "Chiaotzu", "BuuKid", "Vegeta", "Freeza1", "Beerus", "Hit", "RedRibbonSoldier"};
			c.runOnClient(m -> { m.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON); m.options.fov().set(50); });
			for (String t : new String[] {"beam", "ball", "barrage", "disc", "combo", "spiral", "flash"}) {
				s.runOnServer(m -> { var p = PlaythroughTest.player(m); StoryAccess.clear(p); DbcPort.set(p, DbcPort.get(p).copy()); int i = 0; for (var e : Fighter.SUPERS.entrySet()) { if (i >= 7) break; if (dbcport.Fighter.size(e.getKey()) > 1) continue; boolean named = java.util.List.of(who).contains(e.getKey()); if (t.equals("beam") != named) continue; int n = 0; for (var q : e.getValue()) { if (q.t().equals(t) && (!t.equals("ball") || q.size() > 1)) break; n++; } if (n >= e.getValue().size()) continue;
					Fighter q = Fighter.spawn(p, e.getKey(), new Vec3(1000.5 - 6 + i++ * 2, 200, 1014)); q.setup(Fighter.ENEMY, Fighter.FREE, 20000, 1, new dbcport.Story.Step("free", e.getKey(), 1, 20000, 1, null, null, java.util.List.of(), false, 0, null)); q.charge(n); } });
				c.getInput().lookAt(0F, 5F); c.waitTicks(20); c.takeScreenshot("k5-charge-" + t); int arms = s.computeOnServer(m -> (int) PlaythroughTest.player(m).level().getEntitiesOfClass(Fighter.class, PlaythroughTest.player(m).getBoundingBox().inflate(40), f2 -> f2.arms() > 0).size()); yes(t + ": arms move", arms > 0, arms); c.waitTicks(13); c.takeScreenshot("k6-fire-" + t); s.runOnServer(m -> { PlaythroughTest.player(m).level().getEntitiesOfClass(KiProjectile.class, PlaythroughTest.player(m).getBoundingBox().inflate(60)).forEach(net.minecraft.world.entity.Entity::discard); }); PlaythroughTest.edit(s, PlayerData::fill);
			}
			System.out.println("[DBC-TEST] NEW PART PASSED"); return; }
			for (String with : third ? new String[0] : second ? new String[] {"controller"} : new String[] {"key X", "key Z", "mouse"}) {
				boolean pad = with.equals("controller"); Clash.answers = 1; Fighter f = foe(c, s); fire(c, s, pad, f); yes(with + ": the attacks lock together", locked(c, s), share(s)); double at = share(s), hp = s.computeOnServer(m -> (double) f.getHealth()); int body = body(s), n = 0; double min = 1;
				Vec3 was = s.computeOnServer(m -> PlaythroughTest.player(m).position());
				while (share(s) >= 0 && n < 120) {
					switch (with) { case "key X" -> c.getInput().pressKey(DbcPortClient.WAVE); case "key Z" -> c.getInput().pressKey(DbcPortClient.BLAST); case "mouse" -> c.getInput().pressMouse(InputConstants.MOUSE_BUTTON_LEFT); default -> { PadTest.set(c, Pad.SOUTH, true); c.waitTicks(1); PadTest.set(c, Pad.SOUTH, false); } }
					c.waitTicks(pad ? 1 : 2); if (n++ == 5 || n == 14) c.takeScreenshot("k1-clash-" + with.replace(' ', '-')); min = Math.min(min, share(s) < 0 ? 1 : share(s));
				}
				yes(with + ": pressing fast wins", s.computeOnServer(m -> Clash.progress(PlaythroughTest.player(m))) < 0 && n < 110, n + " presses from " + at); c.takeScreenshot("k2-won-" + with.replace(' ', '-')); for (int i = 0; i < 20 && s.computeOnServer(m -> (double) f.getHealth()) >= hp; i++) c.waitTicks(1);
				yes(with + ": the loser is hit", s.computeOnServer(m -> (double) f.getHealth()) < hp, hp + " -> " + s.computeOnServer(m -> f.getHealth())); yes(with + ": the winner is not", body(s) >= body, body + " -> " + body(s)); yes(with + ": the player stands still", s.computeOnServer(m -> PlaythroughTest.player(m).position()).distanceTo(was) < 0.6, was);
				s.runOnServer(m -> StoryAccess.clear(PlaythroughTest.player(m))); c.waitTicks(20); yes(with + ": nothing goes off by itself afterwards", shots(s) == 0, shots(s));
			}
			if (!second && !third) { System.out.println("[DBC-TEST] NEW PART PASSED"); return; }
			if (second) {
			// Nobody presses: the fighter wins and it hurts
			Clash.answers = 1; Fighter f = foe(c, s); fire(c, s, false, f); yes("another one", locked(c, s), ""); int body = body(s); c.waitTicks(20); c.takeScreenshot("k3-losing"); for (int i = 0; i < 260 && body(s) >= body; i++) c.waitTicks(1); yes("without pressing it is lost", body(s) < body, body + " -> " + body(s)); yes("and over", share(s) < 0, share(s));
			System.out.println("[DBC-TEST] NEW PART PASSED"); return; }
			// Stepping out of the way lets go
			Fighter f;
			Clash.answers = 1; f = foe(c, s); fire(c, s, false, f); yes("a third", locked(c, s), ""); s.runCommand("tp @p 1008.5 200 1000.5 0 0"); c.waitTicks(3); yes("whoever leaves lets go", share(s) < 0, share(s));
			System.out.println("[DBC-TEST] answers follow");
		// A fighter that does not answer is simply hit, as before
			Clash.answers = 0; Fighter g = foe(c, s); double hp = s.computeOnServer(m -> (double) g.getHealth()); fire(c, s, false, g); for (int i = 0; i < 6; i++) { System.out.println("[DBC-TEST] look " + shots(s) + " ki " + PlaythroughTest.data(s).ki + " foe " + s.computeOnServer(m -> g.position() + " " + g.getHealth()) + " cam " + share(s)); if (i == 1) c.takeScreenshot("k4-fired"); c.waitTicks(2); } for (int i = 0; i < 80 && s.computeOnServer(m -> (double) g.getHealth()) >= hp; i++) c.waitTicks(1); c.takeScreenshot("k4-no-answer"); yes("no answer, no clash", s.computeOnServer(m -> (double) g.getHealth()) < hp, hp + " at " + s.computeOnServer(m -> g.position() + " alive " + g.isAlive()) + " shots " + shots(s) + " ki " + PlaythroughTest.data(s).ki);
			// The other way round: its attack comes, the player's meets it
			Fighter h = foe(c, s); s.runOnServer(m -> h.charge(0)); c.getInput().holdKeyFor(DbcPortClient.WAVE, 0 + s.computeOnServer(m -> Fighter.SUPERS.get("Vegeta").get(0).wind()) - 2); yes("the player's beam meets the one that comes", locked(c, s), share(s));
			s.runOnServer(m -> StoryAccess.clear(PlaythroughTest.player(m))); c.waitTicks(4); yes("an opponent that is gone has let go", share(s) < 0, share(s)); c.waitTicks(40);
			// Keys work as always again
			int ki = PlaythroughTest.data(s).ki; c.getInput().pressKey(DbcPortClient.BLAST); c.waitTicks(4); yes("the quick shot still works", PlaythroughTest.data(s).ki < ki, ki + " -> " + PlaythroughTest.data(s).ki);
			// Different heights: the player on the ground and the fighter up in the air, and the other way round; both stay where they are
			for (String how : new String[] {"foe above", "player above"}) {
				boolean up = how.equals("foe above"); Clash.answers = 1; Fighter q = foe(c, s); PlaythroughTest.edit(s, x -> { x.tech = 0; x.fill(); }); Vec3 high = new Vec3(1000.5, 212, 1016.5), low = new Vec3(1000.5, 200, 1000.5), mine = up ? low : new Vec3(1000.5, 210, 1000.5), its = up ? high : new Vec3(1000.5, 200, 1016.5);
				if (!up) s.runCommand("fill 1000 209 1000 1000 209 1000 minecraft:glass"); double dy = its.y + 0.9 - mine.y - 1.62; float pitch = (float) -Math.toDegrees(Math.atan2(dy, 16)); s.runCommand("tp @p " + mine.x + " " + mine.y + " " + mine.z + " 0 " + pitch);
				Runnable put = () -> s.runOnServer(m -> { q.setNoGravity(true); q.setPos(its); q.setDeltaMovement(Vec3.ZERO); }); put.run(); c.waitTicks(3); c.getInput().lookAt(0F, pitch); c.getInput().holdKey(DbcPortClient.WAVE); for (int i = 0; i < 44; i++) { put.run(); c.waitTicks(1); } c.getInput().releaseKey(DbcPortClient.WAVE);
				yes(how + ": the attacks lock together", locked(c, s), share(s)); if (!up) s.runCommand("fill 1000 209 1000 1000 209 1000 minecraft:air"); c.waitTicks(2); Vec3 a = s.computeOnServer(m -> PlaythroughTest.player(m).position()), b = s.computeOnServer(m -> q.position());
				for (int i = 0; i < 9; i++) { c.getInput().pressKey(DbcPortClient.WAVE); c.waitTicks(4); if (i == 6) c.takeScreenshot("k7-" + how.replace(' ', '-')); } yes(how + ": it goes on", share(s) >= 0, share(s)); Vec3 a2 = s.computeOnServer(m -> PlaythroughTest.player(m).position()), b2 = s.computeOnServer(m -> q.position());
				yes(how + ": the player stays there", a.distanceTo(a2) < 0.3, a + " -> " + a2); yes(how + ": the opponent stays there", b.distanceTo(b2) < 0.3 && Math.abs(b2.y - its.y) < 3, b + " -> " + b2);
				for (int i = 0; i < 120 && share(s) >= 0; i++) { c.getInput().pressKey(DbcPortClient.WAVE); c.waitTicks(2); } yes(how + ": and is won", share(s) < 0, share(s));
			}
			Clash.answers = 0.6; System.out.println("[DBC-TEST] NEW PART PASSED");
		}
	}
}
