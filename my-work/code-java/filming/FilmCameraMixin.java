package dbcport.test.mixin;

import dbcport.test.FilmCamera;
import net.minecraft.client.Camera;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** While the showcase is filmed, the camera stands where the scene wants it and the player stays visible. */
@Mixin(Camera.class)
abstract class FilmCameraMixin {
	@Shadow private boolean detached;
	@Shadow protected abstract void setPosition(Vec3 p);
	@Shadow protected abstract void setRotation(float yaw, float pitch);
	@Inject(method = "alignWithEntity", at = @At("TAIL")) private void dbcport$film(float partial, CallbackInfo ci) {
		if (FilmCamera.from == null) return; Vec3 p = FilmCamera.from.lerp(FilmCamera.to, partial), v = FilmCamera.fromAt.lerp(FilmCamera.toAt, partial).subtract(p);
		detached = true; setRotation((float) Math.toDegrees(Math.atan2(-v.x, v.z)), (float) -Math.toDegrees(Math.atan2(v.y, Math.hypot(v.x, v.z)))); setPosition(p);
	}
}
