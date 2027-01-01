package dbcport.client.mixin;

import com.mojang.blaze3d.platform.NativeImage;
import java.util.concurrent.CompletableFuture;
import net.minecraft.client.renderer.texture.SkinTextureDownloader;
import net.minecraft.core.ClientAsset;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** A look at every skin before it goes to the graphics card: where are the eyes? */
@Mixin(SkinTextureDownloader.class)
public class SkinTextureDownloaderMixin {
	@Inject(method = "registerTextureInManager", at = @At("HEAD"))
	private void dbcport$eyes(ClientAsset.Texture t, NativeImage im, CallbackInfoReturnable<CompletableFuture<ClientAsset.Texture>> r) { dbcport.client.Eyes.learn(t.texturePath(), im); }
}
