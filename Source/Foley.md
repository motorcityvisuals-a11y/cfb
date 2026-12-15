# Stadium effects

Start both WAV files at the first frame. Each runs for exactly 40 seconds with 1,920,000 stereo frames of 16-bit PCM at 48 kHz. The effects are independent of the PA music. Short fades soften the start and end.

| Stem in `GameDay/Audio` | Integrated loudness | True peak |
| --- | ---: | ---: |
| Crowd.wav | −20.7 LUFS | −8.3 dBTP |
| Flyover.wav | −18.7 LUFS | −5.7 dBTP |
| Sum at unity gain | −19.4 LUFS | −3.6 dBTP |

The crowd swells during the pass at 5–8 seconds, quiets around 10 seconds, then builds into a sustained cheer at 28–36 seconds. The jets sweep from right to left as seen from the west rim, with four staggered passes reaching the listener at 5.31–5.70 seconds. Their sound fades to silence by 18 seconds. The reflections approximate an open bowl. The scene uses edited field recordings from other locations.

## Field recordings

Both contributors released their recordings on Freesound under the [CC0 1.0 Universal public domain dedication](https://creativecommons.org/publicdomain/zero/1.0/). This dedication permits copying, editing and redistribution without attribution. The links identify the sources for future edits.

* [College Football Game.wav by timmyg62](https://freesound.org/people/timmyg62/sounds/328623/) captures a Big Ten crowd and whistles from ground level. Several excerpts play at different speeds and stereo positions. The mix adds simulated hand claps and the reflections of opposite stands. Save the [high-quality MP3](https://cdn.freesound.org/previews/328/328623_5649321-hq.mp3) as `college.mp3`.
* [2 Royal Dutch Airforce F-16 Fighting Falcons flyby by Rudmer_Rotteveel](https://freesound.org/people/Rudmer_Rotteveel/sounds/343746/) supplies the aircraft sound. Four overlapping excerpts have individualized Doppler shifts, stereo movement, low-frequency rumble, turbulent air and echoes. Save the [high-quality MP3](https://cdn.freesound.org/previews/343/343746_4921277-hq.mp3) as `flyby.mp3`.

## Rebuild

The WAV files are ready for playback. Rebuilding them requires Python 3 with NumPy and SciPy, plus FFmpeg on the command path. Put both MP3s in the same folder and run the following from the project root. This overwrites both WAV files.

```sh
python3 Source/stadium_fx.py "/path/to/recordings"
```
