# Official API and cue extraction

Checked 2026-12-12 against official repository docstrings:

- https://github.com/librosa/librosa
- https://github.com/librosa/librosa/blob/main/librosa/core/audio.py
- https://github.com/librosa/librosa/blob/main/librosa/beat.py
- https://github.com/librosa/librosa/blob/main/librosa/core/convert.py
- https://librosa.org/doc/

```python
import json
import numpy as np
import librosa

sr = 22050
hop = 512
y, sr = librosa.load('music.wav', sr=sr, mono=True)
tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, hop_length=hop)
beat_seconds = librosa.frames_to_time(beat_frames, sr=sr, hop_length=hop)
report = {
    'sample_rate': sr,
    'hop_length': hop,
    'time_origin_seconds': 0,
    'tempo_bpm': float(np.asarray(tempo).reshape(-1)[0]),
    'beats_seconds': beat_seconds.tolist(),
}
with open('beats.json', 'w', encoding='utf-8') as output:
    json.dump(report, output, indent=2)
```

The tempo return value can be array-like. Keep cue precision in seconds; if integer render frames are needed, compute `round(time_seconds * fps)` with the pipeline's chosen tie-breaking rule. For a clip starting later on the edit timeline, add its timeline offset after subtracting any source trim.

For transient detection, consult `librosa.onset.onset_detect` for the installed version. Its detection frames and beat frames are not interchangeable editorial meanings.
