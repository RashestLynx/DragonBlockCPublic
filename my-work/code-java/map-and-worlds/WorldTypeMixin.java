package dbcport.client.mixin;

import dbcport.DbcPort;
import dbcport.WorldMap;
import net.minecraft.client.gui.screens.worldselection.WorldCreationUiState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Choosing the world type "Dragon Block C" fills in its seed, so everybody gets the same world. */
@Mixin(WorldCreationUiState.class)
abstract class WorldTypeMixin {
	@Shadow private String seed;
	@Shadow public abstract void setSeed(String s);
	@Inject(method = "setWorldType", at = @At("TAIL"))
	private void dbcport$seed(WorldCreationUiState.WorldTypeEntry type, CallbackInfo ci) {
		boolean ours = type.preset() != null && type.preset().unwrapKey().filter(k -> k.identifier().equals(DbcPort.id("dragon_world"))).isPresent();
		if (ours) setSeed(WorldMap.SEED); else if (WorldMap.SEED.equals(seed)) setSeed("");
	}
}
