package dbcport.client;

import dbcport.ActionPayload;
import dbcport.DbcPort;
import dbcport.Groups;
import dbcport.Skills;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/** The group page: who is in it, invitations, leading, and Instant Transmission to a member. */
public class GroupScreen extends Screen {
	private Groups.Data shown; private int page;
	public GroupScreen() { super(Component.translatable("dbcport.group")); }
	@Override public boolean isPauseScreen() { return false; }
	private int left() { return width / 2 - 150; }
	private int top() { return Math.max(4, height / 2 - 110); }
	private static void act(int op, int who) { DbcPortClient.send(ActionPayload.GROUP, op | who << 4); }
	private Button button(String t, int x, int y, int w, Runnable r) { return addRenderableWidget(Button.builder(Component.literal(t), b -> r.run()).bounds(x, y, w, 16).build()); }
	@Override protected void init() {
		shown = Groups.get(minecraft.player); int l = left(), t = top(), me = Groups.hash(minecraft.player.getUUID());
		if (!shown.in()) {
			if (!shown.invited().isEmpty()) { button("Join " + shown.invited(), l, t + 40, 146, () -> act(Groups.ACCEPT, 0)); button("Decline", l + 154, t + 40, 146, () -> act(Groups.DECLINE, 0)); }
			button("Found a group", l + 50, t + 64, 200, () -> act(Groups.CREATE, 0)); return;
		}
		int y = t + 24; boolean go = DbcPort.get(minecraft.player).skill(Skills.INSTANT) > 0;
		for (Groups.Member m : shown.members()) {
			if (m.hash() != me) { if (go) button("Go there", l + 120, y, 58, () -> { act(Groups.GO, m.hash()); minecraft.gui.setScreen(null); }); if (shown.leader()) { button("Leader", l + 181, y, 58, () -> act(Groups.PROMOTE, m.hash())); button("Send off", l + 242, y, 58, () -> act(Groups.KICK, m.hash())); } }
			y += 17;
		}
		button("Leave", l, t + 200, 146, () -> act(Groups.LEAVE, 0)); if (shown.leader()) button("Dissolve", l + 154, t + 200, 146, () -> act(Groups.DISBAND, 0));
		if (!shown.leader()) return;
		var others = minecraft.getConnection().getOnlinePlayers().stream().filter(p -> { int h = Groups.hash(p.getProfile().id()); return h != me && shown.members().stream().noneMatch(m -> m.hash() == h); }).sorted(java.util.Comparator.comparing(p -> p.getProfile().name())).toList(); if (others.isEmpty()) return;
		if (page * 2 >= others.size()) page = 0; int x = l; for (var p : others.subList(page * 2, Math.min(others.size(), page * 2 + 2))) { button("Invite " + p.getProfile().name(), x, t + 180, 134, () -> act(Groups.INVITE, Groups.hash(p.getProfile().id()))); x += 138; }
		if (others.size() > 2) button(">", l + 280, t + 180, 20, () -> { page++; rebuildWidgets(); });
	}
	@Override public void tick() { super.tick(); if (Groups.get(minecraft.player) != shown) rebuildWidgets(); }
	@Override public void extractBackground(GuiGraphicsExtractor g) { super.extractBackground(g); int l = left() - 6, t = top() - 4; g.fill(l, t, l + 312, t + 226, 0xE0101828); g.fill(l, t, l + 312, t + 16, 0xFFE07A1F); }
	@Override public void extractRenderState(GuiGraphicsExtractor g) {
		super.extractRenderState(g); int l = left(), t = top(); g.centeredText(font, title, width / 2, t, -1);
		if (!shown.in()) { g.textWithWordWrap(font, Component.literal(shown.invited().isEmpty() ? "Up to ten fighters do the same mission together: more enemies come, and every one beaten counts for all." : shown.invited() + " invites you."), l, t + 18, 300, 0xFFC8D0E0); return; }
		int y = t + 28; for (Groups.Member m : shown.members()) { g.text(font, m.name(), l, y, -1); y += 17; }
	}
}
