# 1.3.1 — Finger correction

- Fixed the finger chains in the 1,158 imported animations. Palm bones now map to the palm, and each finger joint reaches its matching joint, including the fingertips.
- Kept the existing root movement, hips, spine, arms and legs unchanged.

Restart the game after installing so cached animations reload. The correction passed offline checks; in-game hand poses still need checking.

# 1.3.0 — Experimental props

- Merged upstream v1.2's prop engine, arm stability changes and asynchronous audio loading.
- Added the Office Chariot chair to the existing imported dance, including NPC sync.
- Added independent ownership and cleanup for multiple props per dance. Existing world objects are left alone.
- Added IShowFlip, bringing the catalog to 1,277 emotes. Ten of upstream's eleven additions were already included, so they weren't duplicated.
- Kept the imported pelvis/spine corrections, music loop trimming, icons, wheel order and NPC recovery fixes.

Office Chariot is the currently configured prop emote. Other Fortnite prop meshes and prop animations still need extraction and conversion.

# VI Emotes 1.2.2

- 1,276 emotes with full animations, audio, and icons, including 1,158 added Fortnite emotes.
- 160 added traversal emotes.
- Fixed the hips/back on the added animations.
- Fixed long silent gaps when imported music repeats.
- Fixed NPCs freezing or staying on an older dance.
- Restored the original icons and packed the full icon set into five textures.
- Updated to pose plugin 1.0.8.

For a new install, download the full collection and then apply the 1.2.2 update. Existing full installs only need the update. Close the game before installing and restart afterward.

Download links and controls are in the [README](README.md).
