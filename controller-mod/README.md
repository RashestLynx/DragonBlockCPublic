# Fighter Pad

Play Minecraft Java with an **Xbox, PlayStation or Switch controller**. Hold a trigger and the face buttons change, as in fighting games. Any key of **any other mod** can go on any button.

- Minecraft **26.4.1**, Fabric Loader 0.20.1 or newer, Fabric API, Java 25
- Works with whatever controller the game's own SDL library knows
- Pointer, scrolling and an on-screen keyboard in every menu
- Shows what the buttons do while you hold a trigger
- Vibrates when you are hit

## Install

1. Install [Fabric](https://fabricmc.net/use/installer/) for 26.4.1.
2. Put [fighter-pad-1.0.0.jar](fighter-pad-1.0.0.jar) and [Fabric API](https://modrinth.com/mod/fabric-api) in your `mods` folder.
3. Plug in or pair your controller, start the game and press a button.

Don't use it together with another controller mod.

## Two layouts

**Fighter** (the start): A jump, X attack, Y use, B swap hands, LB sprint, RB pick block, left stick sneak, right stick change view, D-pad inventory / drop / items, View controller menu, Menu pause. LT + A chat, LT + B commands, LT + X players, LT + Y advancements.

**Classic**: RT attack, LT use, A jump, B drop, X swap hands, Y inventory, LB and RB items, left stick sprint, right stick sneak.

Press **View** (Create, −) to change the layout and the settings.

## Your own binds

Open `config/fighter-pad-binds.properties`. One line is one button:

```
A=jump
LT+Y=key.swapOffhand
RT+X=key.yourmod.special
LT+RT+A=key.yourmod.ultimate
```

- Buttons use the Xbox names by place: `A B X Y LB RB LS RS UP DOWN LEFT RIGHT BACK START`, and `LT RT` when they aren't used as triggers. On Switch, `A` is the lower button.
- `jump sprint sneak slot_next slot_previous pause controller_menu` belong to this mod.
- Everything else is the name of a key. You find the names in `options.txt`: `key_key.attack:key.mouse.left` means `key.attack`.
- After a change choose **Reload binds** in the controller menu.

[examples/dragon-block.properties](examples/dragon-block.properties) is my own layout, for the key names of my private Dragon Block C version. It shows how to use all three trigger layers.

## Build it

`./gradlew build`. `./gradlew runClientGameTest` plays the game with a controller made of software and checks the buttons.

MIT License. Not connected with Mojang, Microsoft, Sony, Nintendo or JinGames.
