// How fast Ki comes back while the button is held, for Java. Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.

	/** Charging Ki by holding the button (my wish): the share of the whole Ki that comes back every four ticks. In full health and with full stamina an empty pool takes eight seconds; the less is left of both, the slower, down to forty seconds. */
	public static double chargeShare(double body, double stamina) { return (0.2 + 0.4 * Math.clamp(body, 0, 1) + 0.4 * Math.clamp(stamina, 0, 1)) / 40; }
