package dbcport;

import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** A blow has landed: on whom, by whom, and how hard (0 an ordinary one, 1 the last of a row, 2 one of a chase). Only for the eyes. */
public record ImpactPayload(int target, int by, int power) implements CustomPacketPayload {
	public static final Type<ImpactPayload> TYPE = new Type<>(DbcPort.id("impact"));
	public static final StreamCodec<RegistryFriendlyByteBuf, ImpactPayload> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, ImpactPayload::target, ByteBufCodecs.VAR_INT, ImpactPayload::by, ByteBufCodecs.VAR_INT, ImpactPayload::power, ImpactPayload::new);
	@Override public Type<ImpactPayload> type() { return TYPE; }
}
