package dbcport.client.mixin;

import dbcport.DbcPort;
import dbcport.client.KiRenderer;
import dbcport.client.Moves;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The Kamehameha stance: hands cupped at the right hip while charging, both palms thrust forward while firing. */
@Mixin(PlayerModel.class)
abstract class PlayerModelMixin extends HumanoidModel<AvatarRenderState> {
	private PlayerModelMixin(ModelPart p) { super(p); }
	@Inject(method = "setupAnim(Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;)V", at = @At("TAIL"))
	private void dbcport$pose(AvatarRenderState s, CallbackInfo ci) {
		int pose = s.getDataOrDefault(KiRenderer.POSE, DbcPort.POSE_NONE);
		float fly = s.getDataOrDefault(KiRenderer.FLIGHT, 0F);
		if (fly > 0 && pose == DbcPort.POSE_NONE) {
			rightLeg.xRot = 0.12F * fly; leftLeg.xRot = fly >= 3 ? 0.1F : 0.35F;
			if (fly >= 3) { set(rightArm, 0.15F, 0F, 0.12F); set(leftArm, 0.15F, 0F, -0.12F); head.xRot = -1.2F; }
			else { Float w = s.getData(KiRenderer.WAY); head.xRot -= (float) Math.toRadians((fly - 1) * 40 * (w == null ? 1 : Math.clamp(w, -0.5F, 1F))); set(rightArm, 0.25F, 0F, 0.3F); set(leftArm, 0.25F, 0F, -0.3F); }
		}
		// Locked on and on foot: real steps backwards (a foot is lifted while it swings back) and to the side (the legs open and close)
		Float way = s.getData(KiRenderer.WAY), side = s.getData(KiRenderer.SIDE); float mv = Math.min(1, s.walkAnimationSpeed * 1.6F), ph = s.walkAnimationPos * 0.6662F;
		if (fly == 0 && way != null && side != null && mv > 0.05F && !s.isPassenger && s.swimAmount == 0) {
			float sin = (float) Math.sin(ph), cos = (float) Math.cos(ph);
			if (way < -0.35F) { rightLeg.xRot = 0.52F * cos * mv; leftLeg.xRot = -rightLeg.xRot; rightLeg.y -= 1.6F * Math.max(0, -sin) * mv; leftLeg.y -= 1.6F * Math.max(0, sin) * mv; }
			else if (Math.abs(side) > 0.5F && way < 0.5F) { float open = 0.07F + 0.21F * (0.5F + 0.5F * cos) * mv; rightLeg.xRot = 0.14F * cos * mv; leftLeg.xRot = -rightLeg.xRot; rightLeg.zRot = open; leftLeg.zRot = -open; rightLeg.y -= 1.4F * Math.max(0, sin) * mv; leftLeg.y -= 1.4F * Math.max(0, -sin) * mv; }
		}
		float[] move = s.getData(Moves.MOVE); if (move != null) Moves.show(move, head, body, rightArm, leftArm, rightLeg, leftLeg, fly > 0 ? 0 : mv);
		if (pose == DbcPort.POSE_RAISE) { set(rightArm, -2.95F, 0F, 0.2F); set(leftArm, -2.95F, 0F, -0.2F); }
		else if (pose == DbcPort.POSE_READY) { set(rightArm, -1.2F + head.xRot, -0.45F + head.yRot, 0F); set(leftArm, -1.2F + head.xRot, 0.45F + head.yRot, 0F); rightLeg.xRot = 0.3F; leftLeg.xRot = -0.3F; }
		// The Fusion Dance: steps towards each other with the arms swinging over, a wave away with a lifted knee, then the fingertips meet
		if (pose >= DbcPort.POSE_DANCE && pose < DbcPort.POSE_DANCE + 6) {
			int step = (pose - DbcPort.POSE_DANCE) % 3; boolean left = pose >= DbcPort.POSE_DANCE + 3; float m = left ? 1 : -1, sway = (float) Math.sin(s.ageInTicks * 0.35F) * 0.08F;
			// "left": the partner is on the left-hand side, and the body leans that way; the one who asked has the partner on the right
			ModelPart near = left ? leftArm : rightArm, far = left ? rightArm : leftArm, in = left ? leftLeg : rightLeg, out = left ? rightLeg : leftLeg;
			if (step == 0) { set(near, 0F, 0F, m * (1.55F + sway)); set(far, 0F, 0F, m * (1.55F + sway) * -1F); in.zRot = m * 0.25F; out.zRot = -m * 0.25F; }
			else if (step == 1) { set(near, 0F, 0F, -m * 0.9F); near.xRot = -0.9F; set(far, 0F, 0F, m * (1.5F + sway) * -1F); in.xRot = -1.1F; in.zRot = -m * 0.2F; head.zRot = -m * 0.25F; }
			else { set(near, 0F, 0F, -m * 2.0F); set(far, 0F, 0F, m * 3.5F); in.zRot = -m * 0.05F; out.zRot = m * 0.55F; body.zRot = -m * 0.12F; head.zRot = m * 0.3F; }
		}
		// The Gammas' ray gun: one arm straight at the target, or both hands on it for the big one
		if (DbcPort.gun(pose)) {
			boolean both = (pose - DbcPort.POSE_GUN) % 2 == 1; set(rightArm, -1.5708F + head.xRot, (both ? -0.3F : 0F) + head.yRot, 0F); if (both) set(leftArm, -1.5F + head.xRot, 0.55F + head.yRot, 0F);
			rightLeg.xRot = 0.35F; leftLeg.xRot = -0.3F;
		}
		if (pose == DbcPort.POSE_CHARGE) {
			set(rightArm, 0.35F, 0F, 0.12F); set(leftArm, -0.75F, 0.95F, 0F);
			rightLeg.xRot = 0.35F; leftLeg.xRot = -0.35F;
		} else if (pose == DbcPort.POSE_FIRE) {
			set(rightArm, -1.5708F + head.xRot, -0.32F + head.yRot, 0F); set(leftArm, -1.5708F + head.xRot, 0.32F + head.yRot, 0F);
			rightLeg.xRot = 0.45F; leftLeg.xRot = -0.35F;
		}
	}
	private static void set(ModelPart p, float x, float y, float z) { p.xRot = x; p.yRot = y; p.zRot = z; }
}
