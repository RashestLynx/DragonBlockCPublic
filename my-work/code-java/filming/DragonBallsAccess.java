package dbcport;

import net.minecraft.server.level.ServerPlayer;

/** Test-only door to package-private code. */
public final class DragonBallsAccess {
	public static boolean place(ServerPlayer p) { return DragonBalls.place(p, 999); }
	private static Fighter dragon(ServerPlayer p) { return p.level().getEntitiesOfClass(Fighter.class, p.getBoundingBox().inflate(40), f -> f.mode() == Fighter.DRAGON && f.isAlive()).stream().findFirst().orElse(null); }
	public static int wishes(ServerPlayer p) { Fighter d = dragon(p); return d == null ? 0 : d.wishes; }
	public static void call(ServerPlayer p, String kind, int wishes) { Fighter d = Fighter.spawn(p, kind, p.position().add(0, 0, 3)); d.setup(Fighter.DRAGON, -1, 1, 0, null); d.wishes = wishes; }
}
