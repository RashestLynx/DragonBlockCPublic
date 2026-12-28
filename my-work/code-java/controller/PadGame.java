package dbcport.client;

/** A screen that plays with the controller's stick, D-pad and face buttons instead of the pointer. */
public interface PadGame {
	/** 0 up, 1 left, 2 down, 3 right */
	void direction(int d);
}
