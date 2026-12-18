# Making the Perch launch film

The bird is a small Blender rig. A pair of pivots flap the wings, the eyes blink with scale keyframes, and the body banks through a full turn. The compositor moves that rendered sequence along two Bézier paths and draws a tapered trail behind it. The interface and typography are drawn at the output resolution. The vertical edition has separate framing for the menu, reply and model selector.

The on-screen example is scripted. Rendering never sends a question or grabs your desktop.

## Rebuild

Work from this directory with Blender 4.3, FFmpeg with libx264, Python 3.12 and the Python dependencies below. Blender renders 110 transparent PNGs with Cycles on CPU. Use a fresh working copy because these commands regenerate files.

```sh
python -m pip install numpy scipy skia-python opencv-python-headless
blender -b -t 6 -noaudio -P flight.py
python beat.py
python motion.py preview
python motion.py
python motion.py v
```

Before running the compositor, add the following static font files under `fonts/` or point `PERCH_FONTS` at a directory with the same layout. The families are available from Google Fonts. Rename the files to match if necessary.

- `inter/Inter_400Regular.ttf` and `inter/Inter_700Bold.ttf`
- `fraunces/Fraunces_400Regular_Italic.ttf` and `fraunces/Fraunces_700Bold.ttf`
- `dm-mono/DMMono_400Regular.ttf`

## Edit

- **flight.py** creates the bird, lighting and camera and saves an editable Blender scene before rendering.
- **beat.py** synthesizes the instruments, clicks, transition sounds and stereo mix at 48 kHz.
- **motion.py** assembles 840 frames at 30 fps. Change the time ranges in `scene()` to recut the film. Use `python motion.py v preview` for a vertical contact sheet.
