package dbcport.client;

import dbcport.ActionPayload;
import dbcport.DbcPort;
import dbcport.Flight;
import dbcport.Formulas;
import dbcport.PlayerData;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.social.EntityPortraitWidget;
import net.minecraft.network.chat.Component;

public class CharacterScreen extends Screen {
	static final int[] COLORS = {0x1A1A1E, 0x4A2F1B, 0x8A5A2B, 0xE8C860, 0xB8402A, 0xE8E8F0, 0x9A7BD0, 0x4A78C8, 0x3FA060, 0xE070A8};
	static final String[] COLOR_NAMES = {"Black", "Dark Brown", "Brown", "Blond", "Red", "White", "Lavender", "Blue", "Green", "Pink"};
	private int race = 1, cls, look;
	/** A new character starts with "RashestLynx's Hair". */
	int hair = 91, color;
	private boolean sheet;
	private PlayerData shown;
	public CharacterScreen() { super(Component.translatable("dbcport.character")); }
	private PlayerData data() { return DbcPort.get(minecraft.player); }
	@Override public boolean isPauseScreen() { return false; }

	private int top() { return height / 2 - (sheet ? 109 : 85); }

	@Override protected void init() {
		sheet = data().created();
		int l = width / 2 - 150, t = top();
		sheet = data().created(); shown = data();
		if (sheet) { hair = shown.hair; color = 0; for (int i = 0; i < COLORS.length; i++) if (COLORS[i] == shown.hairColor) color = i; }
		if (sheet) look = shown.look; preview();
		addRenderableWidget(Button.builder(Component.literal("Body & face"), b -> minecraft.gui.setScreen(new LookScreen(this))).bounds(l + 226, t - 5, 79, 15).build());
		if (sheet) addRenderableWidget(Button.builder(Component.translatable("dbcport.training"), b -> minecraft.gui.setScreen(new TrainingScreen())).bounds(l - 4, t - 5, 79, 15).build());
		if (!sheet) {
			addRenderableWidget(Button.builder(Component.literal("Race: " + Formulas.RACES[race]), b -> { race = (race + 1) % Formulas.RACES.length; look = 0; rebuildWidgets(); }).bounds(l + 110, t + 24, 180, 20).build());
			addRenderableWidget(Button.builder(Component.literal("Class: " + Formulas.CLASSES[cls]), b -> { cls = (cls + 1) % 3; rebuildWidgets(); }).bounds(l + 110, t + 48, 180, 20).build());
			if (race < 3) { hairButton(l + 110, t + 72, 180); addRenderableWidget(Button.builder(Component.literal("Facial hair: " + RaceSkin.BEARDS[RaceSkin.beard(look)]), b -> { look = RaceSkin.nextBeard(look); rebuildWidgets(); for (var q : children()) if (q instanceof Button n && n.getMessage().getString().startsWith("Facial hair: ")) setFocused(n); }).bounds(l + 110, t + 96, 180, 20).build()); } else for (int i = 0; i < 6; i++) bodyButton(i, l + 110 + i % 2 * 91, t + 71 + i / 2 * 18, 89, 17);
			addRenderableWidget(Button.builder(Component.translatable("dbcport.create"), b -> { DbcPortClient.send(ActionPayload.CREATE, race * 3 + cls); if (race < 3) sendHair(); if (look != 0) DbcPortClient.send(ActionPayload.LOOK, look); }).bounds(l + 110, t + 146, 180, 20).build());
			return;
		}
		if (shown.race < 3) hairButton(l + 150, t + 151, 146); else { look = shown.look; bodyButton(0, l + 150, t + 151, 71, 20); bodyButton(5, l + 225, t + 151, 71, 20); }
		int cost = Formulas.attributeCost(shown.attrs);
		for (int i = 0; i < 6; i++) {
			int a = i;
			Button b = addRenderableWidget(Button.builder(Component.literal("+"), x -> DbcPortClient.send(ActionPayload.UPGRADE, a)).bounds(l + 122, t + 27 + i * 18, 16, 16).build());
			b.active = shown.tp >= cost;
		}
		boolean top = shown.fly >= Flight.MAX_LEVEL; int learn = Flight.learnCost(shown.fly);
		Button fly = addRenderableWidget(Button.builder(Component.literal(top ? "Fly maxed" : "Fly +1 (" + learn + " TP)"), x -> DbcPortClient.send(ActionPayload.LEARN_FLY, 0)).bounds(l, t + 175, 146, 20).build());
		fly.active = !top && shown.tp >= learn;
		boolean most = shown.kaioSkill >= Formulas.MAX_KAIO_SKILL; int price = Formulas.kaioCost(shown.kaioSkill);
		Button kaio = addRenderableWidget(Button.builder(Component.literal(most ? "Kaioken maxed" : "Kaioken " + shown.kaioSkill + ": +1 (" + price + " TP)"), x -> DbcPortClient.send(ActionPayload.LEARN_KAIOKEN, 0)).bounds(l, t + 199, 146, 20).build());
		kaio.active = !most && shown.tp >= price;
		{
			Button f = addRenderableWidget(Button.builder(Component.literal("Form: " + (shown.goal != 0 ? dbcport.Forms.goalName(shown.race, shown.goal) : Formulas.pathName(shown.race, shown.path))), x -> minecraft.gui.setScreen(new FormScreen())).bounds(l + 150, t + 175, 146, 20).build());
		}
		if (minecraft.player.getAttachedOrElse(dbcport.Gear.WEIGHT, 0) != 0 || !dbcport.Gear.looks(minecraft.player).isEmpty()) addRenderableWidget(Button.builder(Component.translatable("dbcport.take_off"), x -> { DbcPortClient.send(ActionPayload.TAKE_OFF, 0); onClose(); }).bounds(l + 150, t + 199, 146, 20).build());
		boolean max = shown.skill >= Formulas.maxSkill(shown.race);
		Button b = addRenderableWidget(Button.builder(Component.literal(max ? "Racial Skill maxed" : "Racial Skill +1 (" + Formulas.skillCost(shown.race, shown.skill) + " TP)"), x -> DbcPortClient.send(ActionPayload.SKILL, 0)).bounds(l + 150, t + 128, 146, 20).build());
		b.active = !max && shown.tp >= Formulas.skillCost(shown.race, shown.skill);
	}
	/** The hair has a page of its own, and only the races with hair get to it. */
	private void hairButton(int x, int y, int w) { addRenderableWidget(Button.builder(Component.literal(sheet ? "Hairstyle" : "Hairstyle: " + Hair.name(hair)), b -> minecraft.gui.setScreen(new HairScreen(this))).bounds(x, y, w, 20).build()); }
	void chooseHair(int style, int c) { hair = style; color = c; if (sheet) sendHair(); }
	/** Shows the chosen hair on the figure, on the character page of a finished character too. */
	void previewHair() { PlayerData d = sheet ? data().copy() : PlayerData.create(race, cls); d.hair = hair; d.hairColor = COLORS[color]; d.look = look; Looks.preview = d; }
	private void bodyButton(int part, int x, int y, int w, int h) {
		int r = sheet ? shown.race : race; addRenderableWidget(Button.builder(Component.literal(RaceSkin.PARTS[part] + " " + (RaceSkin.get(r, look, part) + 1)), b -> { look = RaceSkin.next(r, look, part); if (sheet) DbcPortClient.send(ActionPayload.LOOK, look); rebuildWidgets(); }).bounds(x, y, w, h).build());
	}
	private void sendHair() { DbcPortClient.send(ActionPayload.HAIR, ActionPayload.hair(hair, COLORS[color])); }
	int race() { return sheet ? data().race : race; }
	int look() { return look; }
	/** What the player would look like with this body. */
	PlayerData with(int v) { look = v; PlayerData d; if (sheet) { d = data().copy(); DbcPortClient.send(ActionPayload.LOOK, v); } else { d = PlayerData.create(race, cls); d.hair = hair; d.hairColor = COLORS[color]; } d.look = v; return d; }
	private void preview() {
		if (sheet) { Looks.preview = null; return; }
		PlayerData d = PlayerData.create(race, cls); d.hair = hair; d.hairColor = COLORS[color]; d.look = look; Looks.preview = d;
	}
	@Override public void removed() { Looks.preview = null; super.removed(); }
	@Override public void tick() { super.tick(); if (data() != shown) rebuildWidgets(); }

	@Override public void extractBackground(GuiGraphicsExtractor g) {
		super.extractBackground(g);
		int l = width / 2 - 155, t = top() - 5, h = sheet ? 228 : 180;
		g.fill(l, t, l + 310, t + h, 0xD0101828); g.fill(l, t, l + 310, t + 16, 0xFFE07A1F);
	}
	@Override public void extractRenderState(GuiGraphicsExtractor g) {
		super.extractRenderState(g);
		int l = width / 2 - 150, t = top(), w = 0xFFFFFFFF, y = 0xFFFFD84A;
		g.centeredText(font, title, width / 2, t - 1, w);
		if (!sheet) {
			int[] a = Formulas.start(race); StringBuilder s = new StringBuilder();
			for (int i = 0; i < 6; i++) s.append(Formulas.ATTRS[i], 0, 3).append(' ').append(a[i]).append(' ');
			g.centeredText(font, s.toString().trim(), l + 200, t + 126, y);
			// Barely follows the mouse, so the hair stays in view
			EntityPortraitWidget.extractEntityInInventoryFollowsMouse(g, l, t + 20, l + 100, t + 170, 55F, 0.0625F, 0.004F, minecraft.getEntityRenderDispatcher().extractEntity(minecraft.player, 1F));
			return;
		}
		PlayerData d = data();
		for (int i = 0; i < 6; i++) {
			int f = d.formAttr(i);
			g.text(font, Formulas.ATTRS[i] + ": " + d.attrs[i] + (f != d.attrs[i] ? " (" + f + ")" : ""), l, t + 31 + i * 18, w);
		}
		g.text(font, "Upgrade: " + Formulas.attributeCost(d.attrs) + " TP" + (dbcport.Config.get().mindRequirement ? "   Mind " + dbcport.Skills.mind(d) + "/" + d.attrs[Formulas.MND] : ""), l, t + 144, y);
		String[] r = {Formulas.RACES[d.race] + ", " + Formulas.CLASSES[d.cls], "Training Points: " + d.tp, "Form: " + d.formName(), "Racial Skill: " + d.skill + "   Fly: " + d.fly,
			"Melee: " + d.melee(), "Defense: " + d.defense(), "Ki Power: " + d.kiPower()};
		for (int i = 0; i < r.length; i++) g.text(font, r[i], l + 152, t + 31 + i * 14, i == 1 ? y : w);
	}
}
