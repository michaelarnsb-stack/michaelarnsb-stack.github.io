# Extinction film: production source

Short film about human evolution, narrated by Extinction. Rendered in Blender (Cycles, CPU), with synthesized sound and AI narration.

- `src/lib.py`: character, fur, grass, trees, moon, fog, camera
- `src/shots.py`: 3D shots: `python src/shots.py <shot> <start> <end> <step> <samples> <width>`
- `src/scenes.py`: ocean, trilobite, asteroid, Triceratops, fire, winter, cave, night Earth (same arguments)
- `src/hunt.py`, `src/mamsil.py`, `src/wall.py`: silhouettes and textures for the cave wall; run in this order before scene `K`
- `src/queue2.sh`: resumable render of every shot
- `src/edit.py`: the cut, narration text, timing and subtitles
- `src/score.py`: narration, sound effects and music (run before `cinema.py`)
- `src/cinema.py`: grading, title, subtitles, credits, final assembly
- `src/still.py`, `src/check_vo.py`: graded contact sheets; narration check by transcription

Run from a folder that also holds `assets/` and `out/`. Assets are not stored here:

- `assets/mo/*.glb`: `engine/` clips from https://huggingface.co/datasets/codepawl/cmu-mocap-glb
- `assets/kokoro-v1.0.onnx`, `assets/voices-v1.0.bin`: https://huggingface.co/fastrtc/kokoro-onnx
- `assets/img/moon.jpg`: https://svs.gsfc.nasa.gov/4720 (`lroc_color_2k.jpg`)
- `assets/fossil/{tri,mam,tr2}.glb`: Smithsonian 3D scans (Triceratops horridus, Mammuthus primigenius, Coltraneia oufatenensis), https://3d.si.edu
- `assets/img/night.png`: https://svs.gsfc.nasa.gov/30876 (`BlackMarble_2016_global_7km.png`)

Environments: Python 3.11 with `bpy==4.5.18` for rendering; Python 3.13 with `kokoro-onnx scipy soundfile pillow` for sound and assembly.

## Credits

The motion data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. Lunar map: NASA's Scientific Visualization Studio. Night lights: NASA Black Marble 2016. Fossil scans: Smithsonian Institution; their files are marked "All rights reserved", so check the Smithsonian Terms of Use before any commercial use.
