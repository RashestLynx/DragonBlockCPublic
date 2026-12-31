package dbcport.client;

/** Lets the mixin reach SkillControl. */
public final class RushHook {
	private RushHook() {}
	/** A blow into the air is shown to everyone, too; what a blow does that lands, the server knows. */
	public static void swing(net.minecraft.client.Minecraft mc) { if (mc.player != null && mc.player.getMainHandItem().isEmpty() && mc.hitResult != null && mc.hitResult.getType() == net.minecraft.world.phys.HitResult.Type.MISS && dbcport.DbcPort.get(mc.player).created()) DbcPortClient.send(dbcport.ActionPayload.SWING, 0); }
	public static boolean go(net.minecraft.client.Minecraft mc) { return SkillControl.rush(mc); }
}
