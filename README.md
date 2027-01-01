# Dragon Block C guides and controller setup

## I asked JinGames

Before anything else: I asked the makers whether I may share my version for new Minecraft. Their answer was no, and I respect it. My version stays private, and there is no download of it here.

**1. My question**

![My email to JinGames: may I keep my private version, publish an update guide, and share the new version?](guides/emails/1-my-email.png)

**2. The answer from JinGames**

![JinGames: private projects are fine as long as they are not released to the public in any way, no guide on updating their mods, and no sharing or continuing of their projects.](guides/emails/2-answer-from-jingames.png)

**3. My reply**

![My reply: I understand and respect the answer. My version stays private and I will not publish the guide.](guides/emails/3-my-reply.png)

## What this page is

**Dragon Block C** turns Minecraft into Dragon Ball: pick a race, train, fly, transform and fire super attacks. This page shows you how to set it up and how to play it, also with a controller.

## How to set up the mod

The mod itself is not on this page. You get it free from its makers, JinRyuu and JinGames. It runs on **Minecraft Java 1.7.10**, not on Bedrock.

### Download these files

| File | Version | Download |
|---|---|---|
| Forge installer | 10.13.4.1558 for 1.7.10 | [Download Forge](https://maven.minecraftforge.net/net/minecraftforge/forge/1.7.10-10.13.4.1558-1.7.10/forge-1.7.10-10.13.4.1558-1.7.10-installer.jar) |
| JRMCore | 1.3.51 | [Download JRMCore](https://downloads.jingames.net/?iv=1.133&w=mc&n=jrmc&e=j&u=n&mv=1.3.51) |
| JBRA Client | 1.6.52 | [Download JBRA Client](https://downloads.jingames.net/?iv=1.132&w=mc&n=jbra&e=j&u=n&mv=1.6.52) |
| Dragon Block C | 1.4.85 | [Download Dragon Block C](https://downloads.jingames.net/?iv=1.133&w=mc&n=dbc&e=j&u=n&mv=1.4.85) |

You need **all four**, and Minecraft Java **1.7.10** from the Minecraft Launcher. The JinGames links open JinGames' own page for that file, because the mod may only be downloaded from them. All versions: [JinGames downloads](https://main.jingames.net/minecraft-mods/dragon-block-c/downloads-and-installation/).

### Steps

1. **Run Minecraft 1.7.10 once.** In the Minecraft Launcher open **Installations > New installation**, pick version 1.7.10, press Play, then close the game and the launcher.
2. **Install Forge.** Open the Forge installer, choose *Install client* and press OK.
3. **Get the three JinGames files** from the table. Don't open or unpack them.
4. **Put them in your mods folder.** Press **Windows + R**, type `%appdata%\.minecraft` and press Enter. Put the three files in the folder `mods`. Make that folder if it isn't there.
5. **Play.** In the launcher choose the **Forge 1.7.10** profile and press Play.
6. **Check it.** In a world, press **V**. If the character page opens, the mod works.

**Something doesn't work?** See [Setting up the mod](guides/SETUP.md#it-doesnt-work).

## My controller mod: download

Fighter Pad is mine, free and open. It is for new Minecraft and works with any mod there. It does **not** work with the original mod on 1.7.10.

| File | Version | Download |
|---|---|---|
| Fabric installer (Windows) | 2.0.1 | [Download the Fabric installer](https://maven.fabricmc.net/net/fabricmc/fabric-installer/2.0.1/fabric-installer-2.0.1.exe) |
| Fabric API | 0.170.1 for 26.4.1 | [Download Fabric API](https://cdn.modrinth.com/data/P7dR8mSH/versions/PBs6hru1/fabric-api-0.170.1%2B26.4.1.jar) |
| Fighter Pad, my controller mod | 1.0.0 | [Download Fighter Pad](https://github.com/RashestLynx/DragonBlockCPublic/raw/main/controller-mod/fighter-pad-1.0.0.jar) |
| My Dragon Block C buttons, as an example | | [Open the file](https://github.com/RashestLynx/DragonBlockCPublic/blob/main/controller-mod/examples/dragon-block.properties) |

It needs Minecraft Java **26.4.1**. In the Fabric installer pick 26.4.1 and loader 0.20.1 or newer.

Put Fabric API and Fighter Pad in your `mods` folder, connect the controller and start the game. All buttons: [controller guide](guides/CONTROLLER.md).

## How to play

**People keep asking how to fly.** Short answer: hold **C** to raise your power, then press **F** in the original mod (in my version **R**, or jump twice). More: **[How to fly](guides/FLYING.md)**.

| Guide | |
|---|---|
| [How to fly](guides/FLYING.md) | What you need, the buttons, and what to do when it doesn't work |
| [Every skill](guides/SKILLS.md) | All 19: what they do, how to use them, who teaches them |
| [Every super attack](guides/SUPER-ATTACKS.md) | All 28: how to get them and how to fire them |
| [Controller setup](guides/CONTROLLER.md) | All binds for Xbox, PlayStation and Switch, Java and Bedrock |
| [Setting up the mod](guides/SETUP.md) | The original from JinGames, and my own setup |
| [Fighter Pad](controller-mod) | My controller mod for Minecraft 26.4.1 (Fabric), free and open |

## My own work: map, city, planet, characters

Everything I made for my own version and may share is in **[my-work](my-work)**: the 46,080 block map, West City with Capsule Corp, Beerus's planet, new characters and stories, and the code. West City and the planet can be put into any Java world with WorldEdit; the steps are on that page.

![West City](my-work/west-city/pictures/city-1-from-above.png)

<!--videos-->

![Controller](guides/pictures/xbox-3-attacks.png)

## Controller buttons

This is the layout of my own version, for Xbox, PlayStation and Switch. **Hold a trigger and the four face buttons change**, as in the Xenoverse games. To use it with your own mods, take Fighter Pad (above) and [my binds file](controller-mod/examples/dragon-block.properties).

### Java

| Button | Xbox | PlayStation | Switch |
|---|---|---|---|
| Jump. **Twice: fly** | A | ✕ | B |
| Punch, dig (hold) | X | □ | Y |
| Ki blast | B | ○ | A |
| Use, place, talk | Y | △ | X |
| Sprint, fast flight | LT + left stick, or RB | L2 + left stick, or R1 | ZL + left stick, or R |
| Guard. With the left stick: dodge | LB | L1 | L |
| Hold: meditate. Flying: down | left stick, press | L3 | left stick, press |
| Lock on | right stick, press | R3 | right stick, press |
| Choose the item | D-pad left, right | same | same |
| Inventory | D-pad up | same | same |
| Drop | D-pad down | same | same |
| Dragon Block C menu | View | Create | − |
| Pause | Menu | Options | + |

| Hold LT / L2 / ZL and press | Xbox | PlayStation | Switch |
|---|---|---|---|
| Transform (hold) | Y | △ | X |
| Kaioken (hold) | X | □ | Y |
| Back to normal | A | ✕ | B |
| Instant Transmission | B | ○ | A |
| Raise your Ki (hold) | RB | R1 | R |
| Lower your Ki | LB | L1 | L |
| Next form path | D-pad up | same | same |
| Fuse | D-pad left | same | same |
| Ki blade, Ki scythe | D-pad right | same | same |
| Absorb (Majin) | D-pad down | same | same |

**Hold RT / R2 / ZR:** the face buttons are four **Super Attacks**. Hold one to charge, let go to fire. **Hold both triggers:** four **Ultimate Attacks**. D-pad left and right show the next ones.

**In menus:** the left stick moves the pointer, the D-pad jumps from button to button. **A** selects, **B** goes back, **X** is a right click, **Y** moves a stack, the right stick scrolls, and pressing the left stick opens a keyboard. PlayStation: ✕ selects, ○ goes back. Switch: **A** selects, **B** goes back, as in other Switch games.

Pictures: [Xbox](guides/pictures/xbox-1-buttons.png), [PlayStation](guides/pictures/ps-1-buttons.png), [Switch](guides/pictures/switch-1-buttons.png). More in the [controller guide](guides/CONTROLLER.md).

### Bedrock

**From version 0.10.1 you fight with empty hands, nothing to hold:**

| Do this | What happens |
|---|---|
| Punch into the air | Ki Blast |
| Hold sneak, punch, let go of sneak | Charge your attack, then fire |
| Hold sneak, change the slot | Next or last attack |
| Sneak and jump together: tap, hold | Transform, raise your power |
| The same, looking at the ground: tap, hold | Power down, Kaioken |
| Sneak twice, then punch | Instant Transmission to whoever you look at |
| Look straight up, sneak, punch | Dragon Block Menu |
| Jump twice | Fly |

Bedrock does not tell an add-on about any other buttons, so this is as near to the Java buttons as it gets. The old way with the items is still there: Dragon Block Menu, **Fight with empty hands**, off.

| | Xbox | PlayStation | Switch |
|---|---|---|---|
| Use the item in your hand: hold, let go | LT | L2 | ZL |
| Punch | RT | R2 | ZR |
| Item left, right | LB, RB | L1, R1 | L, R |
| Jump. Twice: fly. Hold: rise | A | ✕ | A |
| Sneak: sink, guard, power down | B | ○ | B |
| Sprint, fly faster | left stick, press | L3 | left stick, press |

Tip: in the Dragon Block Menu pick **Attack bar**, then **Fill my bar**. Every attack becomes an item, and LB and RB switch between them.

### The original mod (1.7.10)

It has no controller support of its own. Use Steam Input or another program that turns buttons into keys, with these standard keys:

| Key | What it does | Key | What it does |
|---|---|---|---|
| V | Data sheet | F | Fly |
| C (hold) | Raise your release | R | Turbo |
| G | Transform | H | Transform back |
| X | Action menu | Z | Lock on |
| Ctrl | 2nd function | Alt | 3rd function |
| L | Story | K | Info |
| F4 | Scouter | | |

## Good to know

- **Ki attacks damage the world.** The stronger you are, the bigger the hole. Chests, Dragon Balls and the story buildings stay safe. To switch it off: Bedrock, open the menu, then settings, "Ki attacks tear up the ground". Java, set `worldDamage` to `false` in the mod's file in the `config` folder.
- **Dragon Block C is made by JinRyuu and JinGames.** This page is made by a fan and is not official. Get the mod at **[jingames.net](https://jingames.net)**.
- **There is no copy of the mod here**: no files, no code, no art. The guides describe my private version for new Minecraft. It is not a download, because JinGames does not allow sharing changed copies. Most of it works the same way in the original. The tables say where the keys differ, and the attacks I added are marked.
- Dragon Ball belongs to Akira Toriyama, Bird Studio, Shueisha and Toei Animation.
- The controller mod is under the [MIT License](controller-mod/LICENSE).
