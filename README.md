# VI Emotes - ALL Fortnite Emotes

Fortnite-style emote wheel and custom skeletal pose engine for **GTA VI (build 1.0.2.1)** running on **VODKA 0.7.6+** or **larp-more-better 0.6.1+** with **[VISE 0.6.2+](https://github.com/letilav0/VISE)**.

> Documentazione in italiano disponibile in [`scripts/vi_emotes/LEGGIMI.txt`](scripts/vi_emotes/LEGGIMI.txt).

## Features

- **1,277 Emotes (160 Wheel Pages)** with full animations, audio, and icons: the original 118, 1,158 added Fortnite emotes, and IShowFlip from upstream v1.2.
- **Experimental Props**: Office Chariot spawns a GTA VI office chair for you and up to 12 synced NPCs. The engine supports multiple prop objects per emote, follows the live skeleton, and cleans them up when a dance stops or changes.
- **True Pause Menu Sync (Audio + Animation)**: built-in XAudio2 gapless intro+loop music engine with an OS-level GTA VI pause-state watcher — opening the Pause Menu freezes both the song and every dancing skeleton on the exact frame/sample and resumes in lockstep when unpaused.
- **Walking / Traversal Emotes** (`W` or Left Stick), including 160 added traversal emotes: seamless phase-matched transitions between standing and moving clips with steady, slope-safe locomotion speed.
- **Simulated Cloth & Expressions Sync**: hooks GTA VI's `cloth_job` (`0x048B0590`), `crExpressions` (`0x0435EC20`), `eval_pose` (`0x04DA5740`), and LOD `fast_pose_job` (`0x048AB040`) so clothing physics and muscle/roll helpers follow every emote cleanly.
- **Party Mode / NPC Sync (up to 500 NPCs)**:
  - Queries GTA VI's spatial ped grid (`0x04F8D270`) and `CPed` entity pool (`g_EntityPools`) with continuous 1.0 s budget-safe area rescans.
  - Interrupts active NPC scenarios/sitting/lying down, keeps synced NPCs dancing in place, and locks AI state transitions while immediately releasing any NPC hit by a vehicle, damaged, ragdolled, or killed.
  - **Persistent Sync**: synced NPCs keep dancing even after you exit your own emote (e.g., jumping or moving) until you manually unlock them (`Y` / Triangle or Reset).
- **Reset / Unstuck Button**: instant recovery (`R` on keyboard, `Square` / `X` on controller inside the wheel, or VISE menu) stops all audio, clears any stuck state, and releases all synced NPCs.
- **Seamless Cyclic Loops & Post-Pose IK Guard**: C1-smooth multiplicative loop-seam closure plus Arm & Head/Look-At IK suppression so camera movement never twists arms or head.
- **Full Keyboard + Mouse & Controller Support**: Fortnite-style mouse-wheel page switching, live in-game rebinding for both KB/Mouse and controller from the VISE menu, automatic vehicle-safe wheel toggle (off in vehicles by default so it never interferes with the car radio), plus native PlayStation (DualSense / DualShock) and Xbox controller bindings.
- **Clean HUD & VISE Menu Integration** (`Insert > Extensions & Custom Menus > VI Emotes`): wheel slow-motion and bottom status/sync popups are off by default and toggleable in the menu.

## Installation

### Step 1: Install VISE 0.6.2+ (Required)

> Install **VISE 0.6.2+** before installing the mod.

1. Close the game and download the latest **`VISE-Runner-Bundle-*-windows-x64.zip`** from **[letilav0/VISE Releases](https://github.com/letilav0/VISE/releases/latest)**.
2. Extract the VISE zip to a temporary folder (do **not** extract it directly on top of your runner yet).
3. Double-click **`Install-VISE.cmd`** and select your runner folder (**VODKA** or **larp / larp-more-better**):
   - The installer automatically places VISE in the right directory (the **VODKA root folder**, or **`bin/`** inside **larp / larp-more-better**).
   - If you also use **Kerosene**, pick the **Kerosene + VISE** option inside `Install-VISE.cmd` so both run cleanly through VISE's `ViceHook.dll` bridge (`Insert` = VISE Menu, `F4` = Kerosene).
   - Keep VISE's `xinput1_4.dll` in place (do not overwrite it with another loader).

### Step 2: Install VI Emotes

1. Download from the [Releases](https://github.com/CheesyPoofs346/VI-Emotes/releases) page:
   - **Fresh install:** download the [full collection](https://github.com/CheesyPoofs346/VI-Emotes/releases/tag/fortnite-full-1.2.0), then the [1.3.1 update](https://github.com/CheesyPoofs346/VI-Emotes/releases/tag/fortnite-fingers-1.3.1).
   - **Already have the full collection:** download the **1.3.1 update** only. It includes the animation fixes, plugin, scripts, and icons without downloading the music again.
2. Extract the full archive first, then the **1.3.1 update**, directly into your **VISE root folder** (VODKA root, or `bin/` on `larp-more-better`). Overwrite matching files so they land in:
   ```
   plugins/vi-emotes-pose.asi
   scripts/vi_emotes.luau
   scripts/lib/vi_emotes_rdr*.luau
   scripts/lib/vi_emotes_list.luau
   scripts/vi_emotes/LEGGIMI.txt
   scripts/vi_emotes/poses/*.vian
   scripts/vi_emotes/rdr/...
   scripts/vi_emotes/ui/...
   ```
3. Launch the game. Look for `vi-emotes-pose: ready (..., xaudio2 music ready, pause watcher ready)` and `[VI Emotes] body animations: vi-emotes-pose 1.0.8` in `vise.log`.

## Controls

### Keyboard & Mouse
| Input | Action |
|---|---|
| **Hold `B`** | Open emote wheel (release to play selected emote) |
| **Tap `B`** | Stop player emote / replay last emote |
| **`1`–`8`** / **Mouse** | Select wheel slot (`0` clears selection) |
| **Mouse Wheel** / **`, .`** / **`PgUp` `PgDn`** | Previous / next wheel page |
| **`Y`** | Toggle Party Mode (NPC sync ON/OFF & unlock synced NPCs) |
| **`R`** *(while wheel is open)* | **Reset / Unstuck** (stop emote, music & unlock all NPCs) |
| **`W` `A` `S` `D`** | Move during supported traversal emotes (marked `W` on the wheel); movement cancels stationary emotes |
| **`Space`** | Exit player emote (synced NPCs keep dancing until unlocked) |

### Controller (PlayStation / Xbox)
| Input | Action |
|---|---|
| **Hold `D-Pad Left`** | Open emote wheel (release to play) |
| **Tap `D-Pad Left`** | Stop player emote / replay last emote |
| **Right Stick** | Aim wheel slot |
| **`L1` / `R1`** (`LB` / `RB`) | Previous / next wheel page |
| **`Circle`** (`B`) | Cancel wheel |
| **`Triangle`** (`Y`) | Toggle Party Mode / unlock NPCs while wheel is open |
| **`Square`** (`X`) | **Reset / Unstuck** while wheel is open |
| **Left Stick** | Walk (traversal emotes) or exit player emote |

Custom bindings can be changed directly in-game via **`Insert` -> `Extensions & Custom Menus` -> `VI Emotes` -> `Wheel key (KB/Mouse)` / `Wheel button (Pad)`** (`ESC` cancels, `Backspace` resets to default), or edited in `scripts/.data/vi_emotes.json` (`wheel_key`, `sync_key`, `pad_button`). The **`Wheel in vehicles`** toggle (off by default) is also in the same menu.

## Performance / Lowering Dancing NPCs (Party Mode)

By default, Party Mode (`Y`) recruits up to **500 NPCs** within **500 m**. If you experience FPS drops in crowded areas, you can lower both limits at any time:

- **In-game via VISE Menu**: press **`Insert`** -> **`Extensions & Custom Menus`** -> **`VI Emotes`**, then adjust:
  - **`Max NPCs`** (cycles `50`–`500` in steps of `+50`; wraps back to `50` after `500`)
  - **`NPC sync radius`** (cycles `50`–`500 m` in steps of `+50`)
- **Custom exact values via config file**: close the game and edit `scripts/.data/vi_emotes.json`, setting e.g. `"sync_max": 25` (range `1`–`500`) and `"sync_radius": 30` (range `10`–`500`).

## Building from Source

Requires **Visual Studio 2022 Build Tools** (MSVC x64) on Windows. Open an **x64 Visual Studio Developer Command Prompt** in the repository folder.

```cmd
build-plugin.cmd
test-plugin.cmd path\to\clip.vian
```

- `build-plugin.cmd` builds `vi-emotes-pose.asi` (`/std:c++20 /O2 /W4 /WX`, static CRT).
- `test-plugin.cmd` builds and runs the native animation, music, and NPC checks.
- Python converter tests: `python -m unittest discover -s converter`.
- Luau checks with Lune: `lune run tests/guest_sync.luau` and `lune run tests/music_loop.luau`.

## Repository Layout

- `scripts/vi_emotes.luau` — Wheel UI/HUD, keyboard/mouse/controller input, traversal locomotion, audio bridge, Party Mode NPC sync, Reset/Unstuck, and VISE menu integration.
- `scripts/lib/vi_emotes_rdr.luau` — Catalog loader; the 1,277 entries are split across the `vi_emotes_rdr_part*.luau` files.
- `poseplug/src/plugin.cpp` — Native VISE plugin (pose/fast-pose/expr/cloth hooks, spatial ped grid + pool scanner, mouse wheel hook, XAudio2 gapless music player, OS-level GTA VI pause-state watcher, per-slot frame dedup).
- `poseplug/src/pose_core.hpp` — Pure C++20 `.vian` loader, C1 cyclic loop closure, RAGE skeleton retargeter, live root & missing-track FK compensation, and foot grounding.
- `poseplug/test/` — Offline mathematical verification suite.
- `converter/` — Python tools for converting RDR2 `.ycd` and Fortnite `.glb` animations into `.vian`, importing audio, and building icon sheets.
- `third_party/vise/` — VISE C/C++ plugin SDK headers (MIT licensed).

## Requirements & Compatibility

- **GTA VI Xbox Series X build `1.0.2.1`** running on **VODKA 0.7.6+** or **larp-more-better 0.6.1+** (including combined **VISE 0.6.2+ & Kerosene 0.13.0-alpha** setups)
- **VISE 0.6.2+** (all native RVAs are signature-verified at startup before hooking; updating to VISE 0.6.2+ also resolves the earlier DX12 overlay conflict with VODKA's `MFGUnlocker` / `XeMFG`)

## Credits

- Fortnite expansion and fixes by **[CheesyPoofs346](https://github.com/CheesyPoofs346)**.
- Original **[VI Emotes](https://github.com/skicarver522/VI-Emotes)** by `skicarver522`.

- Built on **[VISE](https://github.com/letilav0/VISE)** by `letilav0` (MIT License).
- Based on the Red Dead Redemption 2 **[Emote Wheel and HUD](https://www.nexusmods.com/reddeadredemption2/mods/11628?tab=files&file_id=34928)** mod on Nexus Mods (emote catalog, assets, and animation conversion base).
