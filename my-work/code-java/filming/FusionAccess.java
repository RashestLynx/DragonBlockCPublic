package dbcport;

/** Lets the tests decide whether a dance works, and look inside. */
public final class FusionAccess {
	private FusionAccess() {}
	/** For filming: the dance goes on at the speed of the pictures. */
	public static void hold(net.minecraft.server.level.ServerPlayer p, int left) { try { var f = Fusion.class.getDeclaredField("DANCES"); f.setAccessible(true); Object n = ((java.util.Map<?, ?>) f.get(null)).get(p.getUUID()); if (n == null) return; var l = n.getClass().getDeclaredField("left"); l.setAccessible(true); l.setInt(n, left); } catch (ReflectiveOperationException e) { throw new RuntimeException(e); } }
	public static void luck(int v) { Fusion.luck = v; }
	public static double chance(PlayerData a, PlayerData b) { return Fusion.chance(a, b); }
	public static double haste(PlayerData d) { return Fusion.haste(d); }
	public static void request(net.minecraft.server.level.ServerPlayer p, int id) { Fusion.request(p, id); }
	public static void group(net.minecraft.server.level.ServerPlayer p, int op, net.minecraft.server.level.ServerPlayer q) { Groups.handle(p, op, q == null ? 0 : Groups.hash(q.getUUID())); }
	public static boolean mind(net.minecraft.server.level.ServerPlayer p, int id) { return Skills.mind(p, DbcPort.get(p), id); }
	public static void pod(net.minecraft.server.level.ServerLevel l, net.minecraft.core.BlockPos p) { Decor.pod(l, p, 3); }
	public static Fighter resident(net.minecraft.server.level.ServerPlayer p, String kind, net.minecraft.world.phys.Vec3 at) { Fighter f = Fighter.spawn(p, kind, at); f.setup(Fighter.RESIDENT, -1, 1, 0, null); return f; }
}
