# Recovered Fortnite audio emotes

The release adds 1,158 recovered Fortnite emotes with audio to the original 118-entry catalog. There are 1,276 entries across 160 wheel pages. The full release ZIP includes the plugin and every catalog animation/audio file.

The importer samples GLB animation at 30 FPS, evaluates parent scale and joint hierarchy, converts coordinates and bone axes, and retargets body/finger tracks through the native pose engine. Recovered audio is mixed to mono 24 kHz, 16-bit PCM WAV. The 160 confirmed imported traversal emotes support game locomotion while preserving animation phase; other imports remain stationary. Existing normalized labels, IDs, source aliases, and animation fingerprints prevent duplicate entries.

Source extraction failures and audio-only recoveries are excluded. Three imported entries contain partial recovered audio. Props, meshes, facial effects, and original Fortnite visual effects are outside this animation/audio collection.

The finger mapping includes the four non-thumb metacarpals on each hand. Unreal's numbered finger joints 01–03 map to RAGE joints 1–3; joint 0 is the separately named metacarpal. The thumb keeps its three-joint mapping. Source rigs without metacarpals retain the destination palm bones. Tests animate fingertips independently on both hands and both source layouts.

## Rebuild an import

Install the pinned dependencies from `converter/requirements-fortnite.txt` and have FFmpeg available. Use relative input/output locations:

```powershell
python converter/fortnite_archive_to_vian.py Fortnite-Emotes.zip --repo . --output overlay
python converter/validate_fortnite_import.py overlay
python -m unittest discover -s converter -p test_fortnite_archive.py
```

The importer supports the split catalog used by the full release. Each module stays below VISE's default source limit. The 20-action menu browser avoids the large-catalog initialization budget failure. Mojibake name repair removes one duplicate Miku entry while retaining the original working clip.

## Validation

All imported VIAN files and 1,806 imported WAV files passed format, finite-pose, quaternion, reference, and duplicate checks. Offline native checks cover alternate bone-axis conventions, grounding, and loop seams. The mod starts in-game and sample original emote animation/audio playback was observed. Each imported clip has not been individually playtested, and NPC performance/audio synchronization remain subject to gameplay testing.

## Pelvis and runtime revision 1.0.8

Regenerate the imported clips with the current converter. Pelvis entries now carry the bind-delta bit, just like the torso. The former pelvis-to-Spine0 anatomical calibration was unstable on rigs whose first vertebra is nearly coincident with the pelvis and offset mostly horizontally. Only the pelvis flag and its four rotation channels change; all other imported channels and all original clips are preserved. The native 1.0.8 update also corrects imported audio loop edges and NPC recovery.

Imported VIAN clips set the anatomical-frame flag (bit 2). Conversion removes each source bone's complete bind rotation and constructs a longitudinal/forward reference frame. The native engine calibrates that frame to the target skeleton, including roll and landmarks on separate branches. Live facing includes the clip body basis. Pelvis/torso entries carrying the bind-delta flag use the validated standing snapshot as their target neutral posture, with a bind-pose fallback for incomplete or non-standing snapshots. Source bends remain relative to the selected neutral posture. The current update includes regenerated pelvis clips and plugin 1.0.8; the original RAGE retargeting path remains compatible.

The wheel's generated `vi_emotes_icons` module selects regions from five icon sheets rather than loading 1,276 independent images into the renderer's bounded texture pool. Original and imported PNGs remain unchanged. `converter/test_emote_atlas.py` checks original/imported IDs, sheet boundaries, transparency, and region placement. `test_anatomical` covers standing-vs-bind spinal curvature, both facing directions, source bends, repeated calibration, and incomplete-snapshot fallback.

Imported looping audio requests near-silence trimming at the XAudio2 buffer's loop region. The first traversal starts at sample zero, preserving the initial cue; subsequent repeats skip near-silent outer padding. Short pauses and original audio boundaries remain unchanged. No WAV files are rewritten. `test_music --device` exercises intro-to-infinite-loop playback and pause/resume with a muted source voice.

NPC sync uses stand-still tasks or in-place scenarios without hard entity freezing and keeps base animation jobs enabled. Guest state tracks the requested clip so late failures cannot cancel replacements; maintenance repairs missed switches. The native plugin rebinds an in-place LOD bone-count change and reports missing pose tracks for fallback/retry. Distant off-screen fallbacks wait until visible or nearby before retrying. `test_npc` and `tests/guest_sync.luau` cover these transitions without attaching to a game.
