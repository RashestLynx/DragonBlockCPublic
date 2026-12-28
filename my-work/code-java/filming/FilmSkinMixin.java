package dbcport.test.mixin;

import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.core.ClientAsset;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.player.PlayerModelType;
import net.minecraft.world.entity.player.PlayerSkin;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** In films the player wears the user's own Bedrock skin. While the mod's hair shows (any Super Saiyan form) the hood is down. Races with a body of their own keep it. */
@Mixin(value = AbstractClientPlayer.class, priority = 1500)
abstract class FilmSkinMixin {
	@Inject(method = "getSkin", at = @At("RETURN"), cancellable = true)
	private void film$skin(CallbackInfoReturnable<PlayerSkin> ci) {
		if (!String.valueOf(System.getenv("DBC_PART")).startsWith("film")) return; PlayerSkin own = ci.getReturnValue(); dbcport.PlayerData d = dbcport.DbcPort.get((AbstractClientPlayer) (Object) this);
		if (d.race > 2) return; Identifier id = Identifier.fromNamespaceAndPath("dbcport-test", d.hair < 0 ? "textures/entity/me.png" : "textures/entity/me_down.png");
		ci.setReturnValue(new PlayerSkin(new ClientAsset.ResourceTexture(id, id), own.cape(), own.elytra(), PlayerModelType.WIDE, own.secure()));
	}
}
