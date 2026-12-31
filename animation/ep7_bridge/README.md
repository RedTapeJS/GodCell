# The Bridge (Episode 7), animated scene

Source: `canon/season1_outline`, Episode 7, "THE BRIDGE". 1080p, 24 fps, about 48 seconds, with sound and burned-in subtitles.

The art, clips and finished video are not in this repo, because the repo is public. They are in the project files under `animation/kuro_bridge/`.

## Shot list
| Shot | What happens |
|---|---|
| 00 | Noodle stand, Ren from behind, back to the TV. Camera pushes into the news broadcast |
| 01 | The bridge from the air, traffic frozen, helicopter searchlight |
| 02 | House response team, braced, facing the smoke |
| 03 | The commander |
| 04, 05 | Inside the smoke: boots on the truck roof, the data device goes into the robe |
| 06 | The masked figure as a silhouette in the smoke |
| 07 | A gust clears the smoke |
| 08, imp, rush | He launches. Black and white ink impact frames, then one streak of light |
| 10, white | The force of the movement hits the team. White-out and silence |
| C, F, 11 | The commander's shock, a fallen Bearer, everyone down but two |
| 12 | The hand at the commander's back |
| 13, K | "For your troops' safety, back down." Cut to black on the line |

The locked camera rule is followed: the masked figure is only ever backlit, in shadow or seen from behind.

## Placeholders, not canon
The commander's face, the team's long coats and the voice were made up for this version.

## How it is made
1. `gen.py jobs.json` draws the key frames (Animagine XL 4.0 with SDXL-Lightning). `plates.py` builds the team and aftermath shots.
2. `enc.py shots.json emb.pt` then `vid.py emb.pt jobs.json` animates each one (Wan2.2 TI2V 5B Turbo, `tae.py` decodes).
3. `tts.py` speaks the line (Kokoro). `sound.py` synthesises all music and effects, so there is no licensed audio.
4. `render.sh out.mp4` adds camera moves, smoke, lightning, impact frames and subtitles, then encodes.

It runs on an ordinary 4-core machine with 15 GB of memory: about a minute per drawing and three per clip. Paths at the top of each script point at the working machine.
