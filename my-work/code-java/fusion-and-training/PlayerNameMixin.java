package dbcport.mixin;

import dbcport.DbcPort;
import dbcport.PlayerData;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** A fused fighter goes by both names. */
@Mixin(Player.class)
abstract class PlayerNameMixin {
	@Inject(method = "getDisplayName", at = @At("RETURN"), cancellable = true)
	private void dbcport$fused(CallbackInfoReturnable<Component> ci) { PlayerData d = DbcPort.get((Player) (Object) this); if (d != null && d.fuse > 0 && !d.fuseName.isEmpty()) ci.setReturnValue(Component.literal(d.fuseName)); }
}
