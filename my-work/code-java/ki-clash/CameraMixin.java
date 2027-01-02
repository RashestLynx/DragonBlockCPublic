package dbcport.client.mixin;

import dbcport.client.ClashCamera;
import net.minecraft.client.Camera;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Puts the camera beside a Ki clash, and over the shoulder while locked on. */
@Mixin(Camera.class)
abstract class CameraMixin {
	@Shadow private boolean detached;
	@Shadow protected abstract void setPosition(Vec3 p);
	@Shadow protected abstract void setRotation(float yaw, float pitch);
	@Inject(method = "alignWithEntity", at = @At("TAIL")) private void dbcport$clash(float partial, CallbackInfo ci) {
		Vec3 a = ClashCamera.from, b = ClashCamera.to, c = ClashCamera.fromAt, d = ClashCamera.toAt; if (a == null || b == null || c == null || d == null) { if (detached) { Vec3 v = dbcport.client.LockOn.shoulder(((Camera) (Object) this).position()); if (v != null) setPosition(v); } Vec3 k = dbcport.client.Impact.shaken(partial); if (k != Vec3.ZERO) setPosition(((Camera) (Object) this).position().add(k)); return; }
		Vec3 p = a.lerp(b, partial), v = c.lerp(d, partial).subtract(p); detached = true;
		setRotation((float) Math.toDegrees(Math.atan2(-v.x, v.z)), (float) -Math.toDegrees(Math.atan2(v.y, Math.hypot(v.x, v.z)))); setPosition(p);
	}
}
