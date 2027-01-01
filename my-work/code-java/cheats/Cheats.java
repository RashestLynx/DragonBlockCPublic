package dbcport;

import net.minecraft.commands.arguments.IntegerArgument;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.permissions.Permissions;

/** Not in the original (my wish): /dbc and the page "Cheats". For whoever owns the single-player world, and for operators. The Bedrock version has the same ones. */
public final class Cheats {
	private Cheats() {}
	public static final int MAX_LEVEL = Formulas.MAX_ATTR * 6 / 5 - 11;
	/** The character as it was before the first cheat, for "undo". */
	private static final AttachmentType<PlayerData> BEFORE = AttachmentRegistry.create(DbcPort.id("before_cheats"), b -> b.persistent(PlayerData.CODEC).copyOnDeath());
	private static final AttachmentType<StoryData> STORY = AttachmentRegistry.create(DbcPort.id("story_before_cheats"), b -> b.persistent(StoryData.CODEC).copyOnDeath());
	/** What a button of the page does: {name, command, number}. */
	public record Entry(String name, String what, int n) {}
	public static final List<Entry> PAGE = List.of(new Entry("MAX EVERYTHING", "max", 0), new Entry("Undo all cheats", "undo", 0), new Entry("Fill Body and Ki", "heal", 0),
		new Entry("All forms", "forms", 0), new Entry("All skills", "skills", 0), new Entry("All attacks", "attacks", 0),
		new Entry("+100,000 TP", "addtp", 100000), new Entry("+10 million TP", "addtp", 10000000), new Entry("Full TP", "tp", Formulas.MAX_TP),
		new Entry("Level 100", "level", 100), new Entry("Level 1,000", "level", 1000), new Entry("Level 5,000", "level", 5000),
		new Entry("Good heart", "good", 0), new Entry("Neutral heart", "neutral", 0), new Entry("Evil heart", "evil", 0), new Entry("Finish the story", "story", 0), new Entry("Restart the story", "newstory", 0));
	private static final String[][] PLAIN = {{"max", "everything at the top, all unlocked"}, {"forms", "every transformation"}, {"skills", "every skill at its highest level"}, {"attacks", "every Ki attack"}, {"heal", "fills Body, Ki and Stamina"},
		{"good", "a good heart"}, {"neutral", "a neutral heart"}, {"evil", "an evil heart"}, {"story", "every mission done"}, {"newstory", "the story from the beginning"}, {"undo", "back to before the first cheat"}};

	static void init() {
		net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback.EVENT.register((d, access, env) -> {
			var root = Commands.literal("dbc").executes(c -> help(c.getSource()));
			for (String[] s : PLAIN) root.then(Commands.literal(s[0]).executes(c -> typed(c.getSource(), s[0], 0)));
			root.then(number("level", 1, MAX_LEVEL)).then(number("stats", 1, Formulas.MAX_ATTR)).then(number("tp", 0, Formulas.MAX_TP)).then(Commands.literal("help").executes(c -> help(c.getSource())));
			d.register(root);
		});
	}
	private static com.mojang.brigadier.builder.LiteralArgumentBuilder<CommandSourceStack> number(String n, int lo, int hi) { return Commands.literal(n).then(Commands.argument("number", IntegerArgument.integer(lo, hi)).executes(c -> typed(c.getSource(), n, IntegerArgument.getInteger(c, "number")))); }
	/** The command stands open to all and asks here: a world's owner may cheat even where commands are switched off. */
	private static boolean may(CommandSourceStack s) { return s.permissions().hasPermission(Permissions.COMMANDS_GAMEMASTER) || s.getEntity() instanceof ServerPlayer p && p.level().getServer().isSingleplayerOwner(p.nameAndId()); }
	private static int typed(CommandSourceStack s, String what, int n) throws com.mojang.brigadier.exceptions.CommandSyntaxException { if (may(s)) return run(s.getPlayerOrException(), what, n); s.sendFailure(Component.literal(NO)); return 0; }
	private static final String NO = "Only whoever owns this world may cheat.";
	private static int help(CommandSourceStack s) {
		StringBuilder b = new StringBuilder("Dragon Block C cheats:"); for (String[] x : PLAIN) b.append("\n/dbc ").append(x[0]).append("  ").append(x[1]);
		b.append("\n/dbc level 500  your level, 1 to ").append(MAX_LEVEL).append("\n/dbc stats 2000  all six attributes, 1 to ").append(Formulas.MAX_ATTR).append("\n/dbc tp 50000  your Training Points"); s.sendSuccess(() -> Component.literal(b.toString()), false); return 1;
	}
	/** From the page: the client only sends which button it was. */
	static void button(ServerPlayer p, int i) {
		if (i < 0 || i >= PAGE.size()) return; if (!may(p.createCommandSourceStack())) { tell(p, NO, ChatFormatting.RED); return; }
		run(p, PAGE.get(i).what(), PAGE.get(i).n());
	}
	private static void tell(ServerPlayer p, String t, ChatFormatting f) { p.sendSystemMessage(Component.literal(t).withStyle(f)); }
	/** Exactly this level, the six attributes as alike as they can be. */
	static void toLevel(int[] attrs, int level) { int sum = (Math.clamp(level, 1, MAX_LEVEL) + 11) * 5; for (int i = 0; i < 6; i++) attrs[i] = sum / 6 + (i < sum % 6 ? 1 : 0); }

	static int run(ServerPlayer p, String what, int n) {
		PlayerData d = DbcPort.get(p).copy(); if (!d.created()) { tell(p, "Create your character first.", ChatFormatting.RED); return 0; }
		if (d.fuse > 0 && !what.equals("heal")) { tell(p, "Not while you are fused.", ChatFormatting.RED); return 0; }
		StoryData s = Story.get(p).copy();
		if (what.equals("undo")) {
			PlayerData old = p.getAttached(BEFORE); StoryData tale = p.getAttached(STORY); if (old == null) { tell(p, "There is nothing to undo.", ChatFormatting.RED); return 0; }
			quit(p); DbcPort.set(p, old.copy()); if (tale != null) Story.set(p, tale.copy()); p.removeAttached(BEFORE); p.removeAttached(STORY); shown(p, old); tell(p, "You are as you were before the first cheat.", ChatFormatting.GOLD); return 1;
		}
		if (!what.equals("heal") && !p.hasAttached(BEFORE)) { p.setAttached(BEFORE, d.copy()); p.setAttached(STORY, s.copy()); }
		String said = switch (what) {
			case "max" -> { Arrays.fill(d.attrs, Formulas.MAX_ATTR); forms(d); skills(d); d.techs = -1; d.tp = Formulas.MAX_TP; d.fill(); yield "Everything is at the top and unlocked."; }
			case "forms" -> { forms(d); yield "Every transformation of your race is unlocked."; }
			case "skills" -> { skills(d); yield "Every skill is at its highest level."; }
			case "attacks" -> { d.techs = -1; yield "Every Ki attack is yours."; }
			case "heal" -> { d.fill(); yield "Body, Ki and Stamina are full."; }
			case "level" -> { toLevel(d.attrs, n); d.fill(); yield "You are level " + Forms.level(d.attrs) + "."; }
			case "stats" -> { Arrays.fill(d.attrs, Math.clamp(n, 1, Formulas.MAX_ATTR)); d.fill(); yield "All six attributes are " + d.attrs[0] + "."; }
			case "tp" -> { d.tp = Math.clamp(n, 0, Formulas.MAX_TP); yield "You have " + d.tp + " Training Points."; }
			case "addtp" -> { d.tp = (int) Math.min(Formulas.MAX_TP, (long) d.tp + n); yield "You have " + d.tp + " Training Points."; }
			case "good", "neutral", "evil" -> { s.align = what.equals("good") ? 100 : what.equals("evil") ? 0 : 50; Story.set(p, s); yield "Your heart is " + what + "."; }
			case "story", "newstory" -> {
				quit(p); s.active = false; s.group = 0; s.counts = new ArrayList<>(); s.progress = new ArrayList<>(); if (what.equals("story")) for (Story.Saga a : Story.SAGAS) s.progress.add(a.missions().size()); else s.saga = 0; Story.set(p, s);
				yield what.equals("story") ? "Every mission is done. The villain gangs roam from now on." : "The story starts from the beginning.";
			}
			default -> null;
		};
		if (said == null) return 0; DbcPort.set(p, d); shown(p, d); DbcPort.sound(p, "powerup", 0.6F); tell(p, said, ChatFormatting.GOLD); return 1;
	}
	private static void quit(ServerPlayer p) { Fighter.dismiss(p, false); Training.stop(p); }
	private static void shown(ServerPlayer p, PlayerData d) { if (!Afterlife.dead(p) && p.isAlive()) p.setHealth(DbcPort.mirrorHealth(p, d)); }
	/** The racial skill and God Form, the ways that need a skill or a mission of their own, and full mastery. */
	private static void forms(PlayerData d) {
		d.skill = Formulas.maxSkill(d.race); for (int i : new int[] {Skills.GOD_FORM, Skills.MYSTIC, Skills.ULTRA_INSTINCT, Skills.DESTRUCTION, Skills.KAIOKEN, Skills.POTENTIAL}) d.setSkill(i, Skills.max(i));
		d.flags |= Forms.SS4_KNOWN | Forms.BEAST_KNOWN | Forms.ORANGE_KNOWN; Arrays.fill(d.mastery, 50F);
	}
	private static void skills(PlayerData d) { for (int i = 0; i < Skills.COUNT; i++) d.setSkill(i, i == Skills.FLY ? Flight.MAX_LEVEL : Skills.max(i)); }
}
