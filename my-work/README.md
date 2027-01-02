# My own work

Everything here was drawn, written or built by me for my private Dragon Block C port: a map, a city, a planet, new characters, new stories and the code behind them. You are welcome to look at it and learn from it.

**What is not here:** the port itself. Dragon Block C belongs to JinRyuu and JinGames, and they do not allow sharing changed copies. So nothing here contains their models, pictures, sounds, texts or code, and these files alone are not a playable mod.

This is an unofficial fan project, not made or approved by JinGames, Mojang or the owners of Dragon Ball. The characters belong to their owners; only the drawings are mine.

| Folder | What is in it |
|---|---|
| [map](map) | The drawn Dragon Block C world: 46,080 blocks across, always the same |
| [west-city](west-city) | West City with Capsule Corp: 473,777 blocks, with rooms, a gravity room, healing tanks and a tube road |
| [beerus-planet](beerus-planet) | Beerus's planet: 1,349,456 blocks |
| [other-worlds](other-worlds) | Settings for Namek, Otherworld, Vegeta, the Null Realm and the Time Chamber |
| [characters](characters) | 189 new characters: shapes, pictures, and the scripts that draw them |
| [villains](villains) | Ten villains of my own in two gangs, and the second forms of their leaders |
| [rashestlynx](rashestlynx) | RashestLynx's Hair in all its forms, RashestLynx's Beard and ten more, eyes that change with the form, and two skins |
| [stories](stories) | The texts of eight new sagas |
| [training-items](training-items) | Pictures and texts for Whis's training, and the training drone of the gravity room |
| [code-java](code-java) | Fighting moves, lock-on, Ki clashes, controller, map, fusion, townspeople with daily jobs, menu pages, the straight gun, filming |
| [bedrock-mechanics](bedrock-mechanics) | The same mechanics for Bedrock: fighting moves, lock-on, Ki clashes, craters, LT and its buttons, hair in the wind, the screen display |
| [controller-prompts](controller-prompts) | Pictures of the buttons of PlayStation, Xbox and Switch controllers and of some keys, and the script that draws them |
| [tools](tools) | The scripts that carry the land over to Bedrock, build, test and film |

![The map](map/map.png)

![West City](west-city/pictures/city-1-from-above.png)

![Some of the characters](characters/characters.png)

![The people of West City](characters/West%20City%20people.png)

Sixty-seven townspeople who walk the streets of West City, from office workers to frog men.

## Put West City or Beerus's planet into your own world

You need Minecraft **Java** and the free mod or plugin **WorldEdit** for your version. The files were made for Minecraft **26.4.1**; an older game may not know some of the blocks.

1. **Make a copy of your world first.** The city is 463 x 463 blocks and overwrites what stands there.
2. Download [west-city.schem](west-city/west-city.schem) or [beerus-planet.schem](beerus-planet/beerus-planet.schem): open the link, then press the download button on the right.
3. Start the game once with WorldEdit, then put the file in WorldEdit's `schematics` folder. With the Fabric version that is `config/worldedit/schematics` in your Minecraft folder.
4. Open a **creative** world with cheats. For the city choose flat land; for the planet choose the Void, because it is 356 blocks tall.
5. Stand at the north-west corner of the place, at ground height (for the planet at height 20, or it doesn't fit between the bottom and the top of the world), and type:
   - `//schem load west-city` (or `beerus-planet`)
   - `//paste -a`
6. Wait. The game stands still for a while, the planet takes longer.
7. **Check it:** in the middle of the city stands a big round dome with CAPSULE CORP. on it.

Too much or in the wrong place? Type `//undo`.

Three blocks of the mod were replaced with normal ones: the gravity machine is a lodestone, the healing liquid is water, and the tank doors are iron trapdoors. They look right but do nothing.

## The map

`map.gz` holds the drawing: a height and a kind of land every 20 blocks. `make_world.py` draws it, and `WorldMap.java` in [code-java](code-java/map-and-worlds) turns it into land. It needs a mod around it, so it can't be loaded into a normal game. The seed is `3083510`.

`make_world.py` also makes the rest of the world settings from the Minecraft on your own computer. Those are Mojang's files, so they are not here.

The ready Bedrock world is about 26 GB, which is too big for GitHub. [tools/bedrock-world](tools/bedrock-world) has the scripts that make it.

## The characters

`characters/pictures` has the pictures and `models.json` the shapes that belong to them: boxes with a position, a size and a place on the picture. The movements are missing, because those come from the original mod. Another 33 characters stay private, because their hair or body is built on a model of the original.

## The mechanics

These are my own ideas, not parts of the original mod:

- **Fighting moves:** two rows of five blows, one with kicks; every punch is drawn back before it swings; the last blow throws the opponent, who can be chased twice; opponents strike and react with the same moves; a flash, a short stop and a small shake at a hit; two rushes; a block; and vanishing behind the attacker if the guard goes up at the last moment. All movements are written down once, in [moves.py](bedrock-mechanics/moves.py), for Java and Bedrock.
- **Lock-on:** the view stays on one opponent, and the whole fighter faces it, also while walking or flying backwards.
- **Ki clash:** two strong beams that meet push each other. Whoever presses faster wins.
- **Hair in the wind:** [wind.py](bedrock-mechanics/wind.py) works out how every lock of a haircut bends.
- **Screen display for Bedrock:** [hudui.py](bedrock-mechanics/hudui.py) cuts one line of text into bars, names and buttons.
- **Controller prompts:** grey bars with the buttons of the controller you hold, PlayStation, Xbox or Switch. Drawn by [padart.py](controller-prompts/padart.py), shown by [Pad.java](code-java/controller/Pad.java) and [hudui.py](bedrock-mechanics/hudui.py).
- **Charging Ki:** holding the button fills the Ki again, fast in good shape, slowly with little health and stamina: [Java](bedrock-mechanics/KiCharge.java), [Bedrock](bedrock-mechanics/ki-charge.js).
- **Cheats:** a page in the controller menu and typed commands: everything at the top and unlocked, any level, any number of Training Points, every form, skill and attack, a finished or a fresh story. The character is saved before the first cheat, and undo brings it back. [Java](code-java/cheats/Cheats.java) with its [page](code-java/cheats/CheatScreen.java), [Bedrock](bedrock-mechanics/cheats.js).

The files are for reading and learning. They are pieces of a bigger project, so they don't run alone.
