# Film

[![The film](../media/still-release.jpg)](https://raw.githubusercontent.com/stat1xxx/Astra-6-3-moon-flag/main/media/astra-moon-flag.mp4)

[Watch the film](https://raw.githubusercontent.com/stat1xxx/Astra-6-3-moon-flag/main/media/astra-moon-flag.mp4) · [Full study](../README.md)

| File | What it does |
| --- | --- |
| [`render.py`](render.py) | Draws the film: NASA footage, tracker, zoom on the flag, live graph of the measured edge, verdict |
| [`sound.py`](sound.py) | The sound. The tone's pitch follows the measured edge, so you can hear the flag stop. Opens and closes with a Quindar tone, the beep of Apollo radio |

The graph and every number on screen are read from [`../data/flag_edge.csv`](../data/flag_edge.csv). Nothing on screen is animated by hand.

## Run

Needs `opencv-python`, `cairocffi` and ffmpeg.

```sh
python3 render.py ../apollo11_flag.mov film.mp4
python3 sound.py ../apollo11_flag.mov
ffmpeg -i film.mp4 -i sound.wav -c:v copy -c:a aac -shortest astra-moon-flag.mp4
```

The film uses 0:00 to 0:03 for the claim, then the real measurement: hand on the pole (226 to 234 s), the release in 0.5x slow motion (233.5 to 236.5 s) and the astronaut walking past (253 to 258 s).
