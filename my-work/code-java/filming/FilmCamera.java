package dbcport.test;

import net.minecraft.world.phys.Vec3;

/** Where the showcase camera is and what it looks at, at the start and the end of this tick; from == null leaves the game's own camera. */
public final class FilmCamera {
	public static Vec3 from, to, fromAt, toAt;
	/** The mini-games' time in films, which are shot slower than they play; 0 leaves the real one. */
	public static volatile long clock;
	private FilmCamera() {}
}
