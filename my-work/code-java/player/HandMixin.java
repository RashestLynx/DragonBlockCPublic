package dbcport.client.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import dbcport.client.LooksAccess;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.resources.Identifier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** The arm seen in first person wears the clothes too. */
@Mixin(AvatarRenderer.class)
abstract class HandMixin {
	@ModifyVariable(method = "submitHand", at = @At("HEAD"), argsOnly = true)
	private boolean dbcport$sleeve(boolean own) { return own && !LooksAccess.sleeved(); }
	@Inject(method = "submitHand", at = @At("TAIL"))
	private void dbcport$clothes(PoseStack pose, SubmitNodeCollector out, int light, Identifier skin, ModelPart arm, boolean sleeve, CallbackInfo ci) { LooksAccess.hand(pose, out, light, arm, arm == ((PlayerModel) ((AvatarRenderer<?>) (Object) this).getModel()).rightArm); }
}
