package dbcport.client.mixin;

import dbcport.client.LockOn;
import dbcport.client.Pad;
import net.minecraft.client.Minecraft;
import net.minecraft.client.MouseHandler;
import net.minecraft.client.player.LocalPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The controller is read once a frame, where the game reads the mouse. */
@Mixin(MouseHandler.class)
abstract class MouseHandlerMixin {
	@Inject(method = "handleAccumulatedMovement", at = @At("HEAD"))
	private void dbcport$pad(CallbackInfo ci) { Pad.frame(Minecraft.getInstance()); }
	@Redirect(method = "turnPlayer", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/LocalPlayer;turn(DD)V"))
	private void dbcport$locked(LocalPlayer p, double x, double y) { if (!LockOn.holds()) p.turn(x, y); }
	@Inject(method = "onMove", at = @At("HEAD"))
	private void dbcport$moved(long w, double x, double y, double dx, double dy, CallbackInfo ci) { if (dx != 0 || dy != 0) Pad.mouseMoved(); }
}
