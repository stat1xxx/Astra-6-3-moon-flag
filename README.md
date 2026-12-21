# The Flag That Wasn't Waving

### A frame-by-frame motion study of the Apollo 11 flag

*1 flag. 2,700 frames. 9 tracker settings. 0 wind.*

| The film | The measurement |
| :---: | :---: |
| [![The flag, tracked frame by frame](media/preview.webp)](https://raw.githubusercontent.com/stat1xxx/Astra-6-3-moon-flag/main/media/astra-moon-flag.mp4) | [![Edge position over 80 seconds](figures/01-displacement.png)](figures/01-displacement.png) |
| [Watch the film](https://raw.githubusercontent.com/stat1xxx/Astra-6-3-moon-flag/main/media/astra-moon-flag.mp4) · [Film code](film) | [Data](data) · [Analysis code](analysis) |

**Contents:** [Abstract](#abstract) · [Findings](#findings) · [Background](#1-background) · [Methods](#2-methods) · [Results](#3-results) · [Robustness](#4-does-it-depend-on-the-settings) · [Review](#5-community-review) · [Limitations](#6-limitations) · [Reproduce it](#7-reproduce-it) · [FAQ](#8-frequently-asked-questions)

## Abstract

The American flag planted by Apollo 11 is the most cited piece of evidence that the Moon landing was staged. The claim is that the flag "waves", and waving needs wind.

We measured it. GPT-6.3 Astra tracked the free edge of the flag in NASA's restored live-TV footage of 20 July 1969, one frame at a time, against the black sky behind it.

While an astronaut is turning the pole, the edge moves by up to 26 pixels. When he lets go it makes one swing and comes to rest within **1.7 seconds**. For the next 40 seconds its frame-to-frame scatter is **0.3 to 0.4 pixels**, which is smaller than that of a metal stick planted in the ground in the same shot. An astronaut walks right past the flag at 255 s. The edge moves by less than half a pixel.

The flag moves exactly when a hand moves it, and at no other time. We find no evidence of wind, and the Moon has declined to comment.

## Findings

| | Question | Answer | Evidence | Survives every setting? |
| :---: | --- | --- | --- | :---: |
| **1** | Does the flag move? | Yes, while the pole is being turned. | up to 26 px, [Fig. 1](#31-the-whole-record) | yes |
| **2** | What happens when he lets go? | One swing, then rest. | settles in 1.7 s, [Fig. 2](#32-the-release) | yes, 1.6 to 1.7 s |
| **3** | Does it move on its own afterwards? | No. | 0.34 px std over 17 s, [Table 2](#33-at-rest) | yes |
| **4** | Is that just camera noise? | Yes. A fixed metal stick scatters as much or more. | [Fig. 3](#34-flag-vs-a-stick-in-the-ground) | not retested |
| **5** | Does an astronaut walking past disturb it? | No. | 1.0 px range, 254 to 259 s | yes |
| **6** | So why does it look like it's waving? | It was built to. | [Background](#1-background) | 1969 |

## 1. Background

The Apollo flag was a stock nylon flag of 3 by 5 feet on an aluminium pole. Because there is no air to hold a flag out, a horizontal crossbar was sewn into its top hem [[1]](#references). On Apollo 11 the telescoping crossbar was not fully extended, which left the cloth bunched into permanent ripples. In a still photo, ripples look like wind. That is the whole mystery.

![The flag while the pole is being turned](media/still-hand-on.jpg)

*The problem. The astronaut is twisting the pole into the ground and the flag is moving. Every claim of "waving" comes from moments like this one.*

| Quantity | Earth | Moon | What it means |
| --- | ---: | ---: | --- |
| Air density | 1.2 kg/m³ | ~0 | nothing to push the cloth, nothing to slow it |
| Gravity | 9.81 m/s² | 1.62 m/s² | the cloth hangs more slowly |
| Wind | yes | no | a flag on Earth never fully stops |
| What can move the flag | wind, people, the pole | the pole | |

*Table 1. The regime.*

On Earth, a flag that is left alone still flutters, because air keeps pushing it. In a vacuum, a flag that is left alone should stop once the energy from the last push is gone, and then stay perfectly still. Those two predictions are easy to tell apart on video.

## 2. Methods

```mermaid
flowchart LR
    A["NASA restored live TV<br/>20 July 1969, 30 fps"] --> B["Band of rows across<br/>the top of the flag"]
    B --> C["Brightness profile<br/>per frame"]
    C --> D["Last crossing of the threshold<br/>= free edge, sub-pixel"]
    D --> E["5-frame median<br/>removes video dropouts"]
    E --> F["Displacement vs rest"]
    F --> G["Windows: hand on, release,<br/>alone, astronaut walks past"]
    F -.-> H["Repeat with 3 thresholds<br/>x 3 bands"]
    F -.-> I["Same method on a<br/>metal stick in the ground"]
```

- **Footage.** NASA's partially restored video of the flag raising, released for the 40th anniversary [[2]](#references), 1280×720 at 30 frames per second. The camera stood on the ground and did not move during the analysed minute.
- **Free edge.** The right edge of the flag is bright cloth against black sky. A band of 20 rows across the top of the flag is averaged into one brightness profile per frame. The edge is where the profile last crosses a threshold of 130, interpolated to a fraction of a pixel.
- **Rest position.** The median edge position between 240 and 276 s: 826.99 px.
- **Release.** The last frame in which the astronaut's hand is on the pole, 234.0 s, read off the footage.
- **Settle time.** Seconds from the release until the edge stays within 1 px of rest for a full second.
- **Reference.** The same tracker on the edge of a thin metal stick standing in the ground to the right of the flag. It cannot wave. Whatever it shows is the noise of the 1969 television camera.

All figures and tables are produced by the code in [`analysis/`](analysis) and [`figures/`](figures) from the CSVs in [`data/`](data).

## 3. Results

### 3.1 The whole record

![Edge position from 210 to 290 s](figures/01-displacement.png)

*Figure 1. Position of the flag's free edge relative to rest. Large movements happen only in the yellow band, while the pole is being turned. The spike at 277 s is a single damaged video frame, visible in the footage itself.*

### 3.2 The release

![Zoom on the moment the astronaut lets go](figures/02-release.png)

*Figure 2. The two seconds after the hand leaves the pole. The edge swings once, overshoots by 2 px and is inside the green ±1 px band from 235.7 s on. The film's on-screen counter rounds this up to 2.0 s.*

| One frame before release | Hands off |
| :---: | :---: |
| ![Hand on the pole](media/still-hand-on.jpg) | ![After the release, in slow motion](media/still-release.jpg) |

### 3.3 At rest

| Window | Time (s) | Frames | Std (px) | Range (px) | Max movement (px) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hand on the pole | 214.0 to 233.5 | 585 | 4.92 | 32.8 | **−26.2 to +6.5** |
| Hands off, settling | 233.5 to 237.0 | 105 | 1.72 | 5.8 | −3.7 to +2.0 |
| Flag alone | 237.0 to 254.0 | 510 | **0.34** | 2.4 | −1.7 to +0.7 |
| Astronaut walks past | 254.0 to 259.0 | 150 | **0.22** | 1.0 | −0.5 to +0.5 |
| Flag alone, later | 259.0 to 276.0 | 510 | 0.36 | 1.6 | −0.5 to +1.1 |

*Table 2. The free edge in each window. [Full table](data/windows.csv).*

The quietest window of all is the one in which an astronaut walks right past the flag. On Earth, the air pushed by a passing body would be enough to stir it.

![An astronaut walks past the flag](media/still-walk-past.jpg)

### 3.4 Flag vs a stick in the ground

![Scatter of the flag and of a metal stick in the same windows](figures/03-flag-vs-stick.png)

*Figure 3. Frame-to-frame scatter in three windows where nobody touches either object. The flag is as still as a metal stick standing in the ground, and in all three windows slightly stiller.*

| Window | Flag std (px) | Stick std (px) |
| --- | ---: | ---: |
| 237 to 248 s | 0.30 | 0.51 |
| 254 to 269 s | 0.40 | 0.48 |
| 281 to 290 s | 0.16 | 0.43 |

*Table 3. At rest, the flag is indistinguishable from an object that cannot wave.*

## 4. Does it depend on the settings?

We ran the tracker again with three brightness thresholds and three bands of rows: nine combinations in total.

![Settle time and scatter at rest for nine tracker settings](figures/04-robustness.png)

*Figure 4. Settle time and scatter at rest for every combination.*

| Threshold | Rows | Max movement, hand on (px) | Settle time (s) | Scatter at rest (px) |
| ---: | --- | ---: | ---: | ---: |
| 110 | 205 to 225 | 12.2 | 1.63 | 0.30 |
| 110 | 212 to 232 | 8.6 | 1.63 | 0.47 |
| 110 | 219 to 239 | 9.0 | 1.73 | 1.35 |
| 130 | 205 to 225 | 19.7 | 1.63 | 0.30 |
| **130** | **212 to 232** | **23.0** | **1.73** | **0.41** |
| 130 | 219 to 239 | 41.8 | 1.73 | 0.80 |
| 150 | 205 to 225 | 72.5 | 1.63 | 0.31 |
| 150 | 212 to 232 | 59.8 | 1.73 | 0.35 |
| 150 | 219 to 239 | 58.3 | 1.73 | 0.53 |

*Table 4. The main setting is in bold. [Full table](data/robustness.csv).*

The settle time is the same in every run, 1.6 to 1.7 s. The size of the movement while the pole is turned is not: lower bands and higher thresholds start to catch the astronaut's white suit behind the flag, and the number grows. That number is therefore an upper bound on how far the cloth moved, not a measurement of it. The scatter at rest is largest in the lowest band, which runs close to the top of the astronaut's backpack, and stays near half a pixel everywhere else. The conclusion does not change in any run.

## 5. Community review

This study has not been reviewed yet. If you find a mistake, [open an issue](https://github.com/stat1xxx/Astra-6-3-moon-flag/issues) and it will be listed here with our response, as it should be.

| Reviewer | What they found | Our response |
| --- | --- | --- |
| *you?* | | |

## 6. Limitations

- **One flag, one camera, one minute.** We analysed Apollo 11's live TV only. The 16 mm film shot from the lunar module window and the later missions (Apollo 15's flag is the other famous one) are left to future work.
- **Pixels, not centimetres.** The camera looks at the flag at an angle, so we report pixels. At this distance one pixel is very roughly a centimetre and a half of cloth.
- **1969 television.** The source is a restored broadcast, not a film negative. Restoration can smooth noise. It cannot add or remove a swing that lasts a second.
- **One edge.** We track one edge of the cloth. A flutter that moved the middle of the flag but never its edge would be a very unusual wind.
- **The release time is read by eye** to the nearest frame.

## 7. Reproduce it

You need Python 3 with NumPy, OpenCV and Matplotlib, and the footage: `Apollo_11_EVA_6_H264_720p.mov` from NASA's Scientific Visualization Studio [[2]](#references).

```sh
python3 -m pip install -r requirements.txt
curl -L -o apollo11_flag.mov "https://svs.gsfc.nasa.gov/vis/a010000/a010400/a010458/Apollo_11_EVA_6_H264_720p.mov"

# track the flag and the reference stick
python3 analysis/track_edge.py apollo11_flag.mov 200 290 data/flag_edge.csv
python3 analysis/track_edge.py apollo11_flag.mov 200 290 data/reference_stick_edge.csv --rows 380:400 --cols 880:960 --thr 120

# nine settings, tables, figures
./analysis/robustness.sh apollo11_flag.mov
python3 analysis/stats.py
python3 figures/make_figures.py
```

`stats.py` prints every table in this README. The film can be rebuilt with `film/render.py` and `film/sound.py` (needs `cairocffi` and ffmpeg).

| Folder | Contents |
| --- | --- |
| [`analysis/`](analysis) | Edge tracker, robustness runs, statistics |
| [`data/`](data) | Every measured position, frame by frame, and the summary tables |
| [`figures/`](figures) | Every figure and the script that draws it |
| [`film/`](film) | The code that renders the film and its sound |
| [`media/`](media) | The film and stills |

## 8. Frequently asked questions

**Is this real?**
The footage is NASA's, the measurements are real and every number above can be rebuilt from the CSVs in [`data/`](data) in under a minute.

**Does this prove the Moon landing happened?**
No single video proves that. This one shows something narrower: the flag in this footage behaves the way cloth behaves without air, and not the way it behaves with it.

**Then why does it look like it's waving?**
Because of the crossbar and the ripples it left in the cloth. A rippled flag that is standing still looks exactly like a flag in the wind, as long as you only look at one frame.

**Couldn't they have filmed it in a studio with no wind?**
You would still need a studio with no air. That is a harder thing to build in 1969 than it sounds.

**Why does the flag stop so quickly in a vacuum? Shouldn't it swing forever?**
Without air it swings for longer than it would on Earth, but not forever. The cloth bends, the pole flexes and the hem rubs on the crossbar, and all of that turns motion into heat. One swing is what that costs here.

**What is the sound in the film?**
The pitch of the tone follows the measured edge. You can hear the flag stop.

## Statements

**Ethics.** No flags were disturbed for this study. One was disturbed in 1969, by its owners.
**Author contributions.** [@0x_stat1x](https://x.com/0x_stat1x) asked the question. GPT-6.3 Astra wrote the tracker, ran the measurements and made the film. NASA supplied the Moon.
**Funding.** None. The footage is free.
**Data availability.** All of it, right here.

## References

1. Platoff, A. M. *Where No Flag Has Gone Before: Political and Technical Aspects of Placing a Flag on the Moon.* NASA Contractor Report 188251, 1993.
2. NASA Scientific Visualization Studio. *Apollo 11 40th Anniversary: Partially Restored Video of Raising the American Flag.* ID 10458, 2009. https://svs.gsfc.nasa.gov/10458/
3. Jones, E. M. and Glover, K. (eds.) *Apollo 11 Lunar Surface Journal.* NASA History Office. https://www.nasa.gov/history/alsj/

---

<sub>For entertainment. "ASTRA 6.3" is how this project presents its work. The motion measurements are real and reproducible from public NASA footage, but this is not a peer-reviewed study. Footage: NASA.</sub>
