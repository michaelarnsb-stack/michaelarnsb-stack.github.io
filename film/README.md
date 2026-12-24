# Extinction film: production source

Short film about human evolution, narrated by Extinction. Rendered in Blender (Cycles, CPU), with synthesized sound and AI narration.

- `src/lib.py`: character, fur, grass, trees, moon, fog, camera
- `src/shots.py`: 3D shots: `python src/shots.py <shot> <start> <end> <step> <samples> <width>`
- `src/audio.py`: narration and soundtrack
- `src/finish.py`: grading, subtitles, final assembly

Run from a folder that also holds `assets/` and `out/`. Assets are not stored here:

- `assets/mo/*.glb`: `engine/` clips from https://huggingface.co/datasets/codepawl/cmu-mocap-glb
- `assets/kokoro-v1.0.onnx`, `assets/voices-v1.0.bin`: https://huggingface.co/fastrtc/kokoro-onnx
- `assets/img/moon.jpg`: https://svs.gsfc.nasa.gov/4720 (`lroc_color_2k.jpg`)

Environments: Python 3.11 with `bpy==4.5.18` for rendering; Python 3.13 with `kokoro-onnx scipy soundfile pillow` for sound and assembly.

## Credits

The motion data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. Lunar map: NASA's Scientific Visualization Studio.
