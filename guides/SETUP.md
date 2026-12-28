# How to set up Dragon Block C

The original mod runs on **Minecraft Java 1.7.10 with Forge**. Get it from its makers: **[jingames.net](https://jingames.net)**. Don't download it from anywhere else.

## The original

### What you need

| | Version | Where |
|---|---|---|
| Minecraft Java | 1.7.10 | Minecraft Launcher |
| Forge | 10.13.4.1558 (the one JinGames links) or newer for 1.7.10 | [files.minecraftforge.net](https://files.minecraftforge.net/net/minecraftforge/forge/index_1.7.10.html) |
| JRMCore, the base of all JinGames mods | 1.3.51 | [JinGames downloads](https://main.jingames.net/minecraft-mods/dragon-block-c/downloads-and-installation/) |
| JBRA Client, looks and animations | 1.6.52 | the same page |
| Dragon Block C | 1.4.85 | the same page |

These three JinGames versions belong together. JinGames marks this build "stability unconfirmed", so copy your world before you update.

### Steps

1. In the Minecraft Launcher, run **1.7.10** once, then close the game and the launcher.
2. Open the **Forge** installer, choose *Install client* and press OK. If Windows can't open the installer, install [Java 8](https://adoptium.net/temurin/releases/?version=8) first.
3. Download the three files from [JinGames](https://main.jingames.net/minecraft-mods/dragon-block-c/downloads-and-installation/). The links with the mod names are the files you need. The *INSTALLER* links are programs that do step 4 for you.
4. Press **Windows + R**, type `%appdata%\.minecraft` and press Enter. Put the files in the folder `mods` (make it if it isn't there). Don't open or unpack them.
5. In the launcher choose the **Forge 1.7.10** profile and press Play.
6. In a world, press **V** and make your character. Then read [How to fly](FLYING.md).

Your `mods` folder should have these three files:

```
.minecraft
└── mods
    ├── JRMCore-v1.3.51.jar
    ├── JBRA-Client-v1.6.52.jar
    └── DragonBlockC-v1.4.85.jar
```

### It doesn't work?

| What happens | What to do |
|---|---|
| The game closes at the start | Check that all three files are there, in the versions above, and only once each |
| It still closes | Take other mods out of `mods` and try again. In the launcher profile, under *More options*, use the standard Java and not a newer one |
| There is no Forge profile | Run 1.7.10 once, close the launcher completely, and install Forge again |
| The game starts, but **V** does nothing | Choose the Forge profile, and look for Dragon Block C under **Mods** in the main menu |
| "Invalid or corrupt jarfile" | You opened a mod file. Don't open it, only put it in `mods` |
| You have Bedrock, a console or a phone | The original mod doesn't run there |

## My setup

I play a private version that I had moved to new Minecraft. **It is not here and I can't share it**: the mod, its art and its sounds belong to JinRyuu and JinGames, all rights reserved. This is what it runs on:

| | Version |
|---|---|
| Minecraft Java | 26.4.1 |
| Fabric Loader | 0.20.1 |
| Fabric API | 0.170.1+26.4.1 |
| Java | 25 |
| Memory | 4 GB or more is comfortable |

It has a folder of its own, so it doesn't mix with my other mods. You can do that with any modpack:

1. Install Fabric with the [Fabric installer](https://fabricmc.net/use/installer/).
2. In the launcher open **Installations > New installation** and pick the Fabric version.
3. Under **Game directory** choose a new empty folder.
4. Put your mods in a folder `mods` inside it.

## The controller mod

[Fighter Pad](../controller-mod) is mine and free. It is for new Minecraft, **not** for the original mod on 1.7.10. It needs:

| | Version |
|---|---|
| Minecraft Java | 26.4.1 |
| Fabric Loader | 0.20.1 or newer |
| [Fabric API](https://modrinth.com/mod/fabric-api) | for 26.4.1 |
| Fighter Pad | [1.0.0](../controller-mod/fighter-pad-1.0.0.jar) |

Install Fabric, put Fabric API and Fighter Pad in `mods`, connect your controller and start the game. All buttons: [Controller setup](CONTROLLER.md).
