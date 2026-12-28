package dbcport.client.mixin;

import dbcport.client.Pad;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.ClientInput;
import net.minecraft.client.player.KeyboardInput;
import net.minecraft.world.entity.player.Input;
import net.minecraft.world.phys.Vec2;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The controller's stick and buttons on top of the movement keys. */
@Mixin(KeyboardInput.class)
abstract class KeyboardInputMixin extends ClientInput {
	@Inject(method = "tick", at = @At("TAIL"))
	private void dbcport$pad(CallbackInfo ci) {
		var p = Minecraft.getInstance().player; if (p == null) return; float[] m = Pad.move(); Input k = keyPresses; boolean rush = Pad.boostFlight(p); float f = m == null ? 0 : m[0], l = m == null ? 0 : m[1];
		keyPresses = new Input(k.forward() || f > 0.3F || rush, k.backward() || f < -0.3F && !rush, k.left() || l > 0.3F, k.right() || l < -0.3F, k.jump() || Pad.jump(), k.shift() || Pad.sneak(p), k.sprint() || Pad.boost());
		if (m != null) moveVector = new Vec2(l, f); // how far the stick is pushed is how fast the player walks
	}
}
