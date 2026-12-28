package dbcport.test.mixin;

import dbcport.client.AirBoxingScreen;
import dbcport.client.ConcentrationScreen;
import dbcport.test.FilmCamera;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** The mini-games run by the clock; a film is slower than the clock, so there they get the film's time. */
@Mixin({AirBoxingScreen.class, ConcentrationScreen.class})
abstract class FilmClockMixin {
	@Redirect(method = {"begin", "step", "direction", "pick", "extractRenderState"}, at = @At(value = "INVOKE", target = "Ljava/lang/System;currentTimeMillis()J"), require = 1)
	private long film$clock() { return FilmCamera.clock != 0 ? FilmCamera.clock : System.currentTimeMillis(); }
}
