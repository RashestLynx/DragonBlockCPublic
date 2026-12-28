package dbcport.client.mixin;

import dbcport.client.RaceSkin;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.world.entity.player.PlayerSkin;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Races with a body of their own wear it instead of the player's skin. */
@Mixin(AbstractClientPlayer.class)
abstract class AbstractClientPlayerMixin {
	@Inject(method = "getSkin", at = @At("RETURN"), cancellable = true)
	private void dbcport$race(CallbackInfoReturnable<PlayerSkin> ci) { PlayerSkin own = ci.getReturnValue(), now = RaceSkin.apply((AbstractClientPlayer) (Object) this, own); if (now != own) ci.setReturnValue(now); }
}
