package fighterpad;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.screen.v1.ScreenEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;

public final class FighterPad implements ClientModInitializer {
	@Override public void onInitializeClient() {
		ClientTickEvents.START_CLIENT_TICK.register(Pad::tick);
		ScreenEvents.AFTER_INIT.register((mc, s, w, h) -> ScreenEvents.afterExtract(s).register(Pad::draw));
		HudElementRegistry.addLast(Identifier.fromNamespaceAndPath("fighterpad", "hints"), g -> Pad.hud(g, Minecraft.getInstance()));
	}
}
