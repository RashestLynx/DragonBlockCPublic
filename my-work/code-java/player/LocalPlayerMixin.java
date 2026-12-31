package dbcport.client.mixin;

import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.Pose;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Nobody crouches: no slow steps either, only under a ceiling that leaves no room to stand. */
@Mixin(LocalPlayer.class)
abstract class LocalPlayerMixin {
	@Inject(method = "isCrouching", at = @At("RETURN"), cancellable = true)
	private void dbcport$upright(CallbackInfoReturnable<Boolean> ci) { if (ci.getReturnValueZ() && !((LocalPlayer) (Object) this).hasPose(Pose.CROUCHING)) ci.setReturnValue(false); }
}
