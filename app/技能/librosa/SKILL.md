---
name: librosa
description: "用 librosa 分析音乐节拍、起音、节奏和音频特征，输出供动画卡点使用的秒级时间轴或帧号。用于音画同步与离线音频分析。"
metadata:
  origin: local-adapter
---

# Audio analysis with librosa

Read [official API and timing example](references/official.md). Reuse the project's Python environment and inspect the installed librosa version before calling its API.

Load audio with a deliberate sample rate and channel strategy. `librosa.load` resamples and mixes to mono by default; use `sr=None` when preserving the original rate matters. Work on an analysis copy while retaining the source audio for delivery.

Choose onsets for individual transients and beat tracking for a rhythmic grid. The estimated tempo is evidence, not an editorial decision: half/double tempo and quiet passages often need listening. Export event timestamps in seconds, with the analysis sample rate and hop length. Convert frames with the same sample rate and hop length used by the analysis.

Map seconds to animation frames only at the final target FPS and document the rounding rule. Add any source-trim or timeline offset explicitly. Do not re-time a voiceover simply to put every word on a beat.

Inspect a waveform or onset curve and listen around selected events before using them as cue points. Deliver a JSON/CSV cue sheet with method, tempo estimate, time origin and any manual changes. Preserve separate beat, onset and editorial event lists.
