package dbcport.mixin;

import dbcport.Flight;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Servers kick players who float for four seconds; someone flying with Ki is allowed to. */
@Mixin(ServerGamePacketListenerImpl.class)
abstract class ServerGamePacketListenerMixin {
	@Shadow public ServerPlayer player;
	@Shadow private int aboveGroundTickCount;
	@Inject(method = "tick", at = @At("HEAD"))
	private void dbcport$fly(CallbackInfo ci) { if (Flight.mode(player) != Flight.OFF || dbcport.Clash.in(player)) aboveGroundTickCount = 0; }
}
