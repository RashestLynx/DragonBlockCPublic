package dbcport.client.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dbcport.DbcPort;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.FirstPersonHandsAndItemsRenderer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.state.level.PlayerRenderState;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** In first person the bare arm lies across the view; with the ray gun it is stretched out straight ahead, the gun upright. */
@Mixin(FirstPersonHandsAndItemsRenderer.class)
abstract class GunArmMixin {
	@Shadow private void submitPlayerHand(PoseStack pose, SubmitNodeCollector out, int light, HumanoidArm arm, PlayerRenderState state) { }
	@Inject(method = "submitPlayerArm", at = @At("HEAD"), cancellable = true)
	private void dbcport$straight(PoseStack pose, SubmitNodeCollector out, int light, float lowered, float swing, InteractionHand hand, HumanoidArm arm, PlayerRenderState state, CallbackInfo ci) {
		var p = Minecraft.getInstance().player; if (p == null || arm != HumanoidArm.RIGHT || !DbcPort.gun(DbcPort.pose(p))) return;
		pose.pushPose();
		// The model's arm hangs down from (-5, 2): the shoulder goes low to the right, the hand forward, the front of the model up
		pose.translate(0.04F, -0.45F - 0.6F * lowered, 0.02F); pose.rotateDegrees(Axis.YP, 180F); pose.rotateDegrees(Axis.XP, 90F);
		// The game holds a bare arm a little away from the body, a tenth of a radian
		pose.translate(-0.3125F, 0.125F, 0F); pose.rotateDegrees(Axis.ZP, -5.73F); pose.translate(0.3125F, -0.125F, 0F);
		submitPlayerHand(pose, out, light, arm, state); pose.popPose(); ci.cancel();
	}
}
