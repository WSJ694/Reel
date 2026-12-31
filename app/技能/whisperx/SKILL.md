---
name: whisperx
description: "用 WhisperX 转写并强制对齐音频，生成逐词时间戳、字幕和可选说话人标签。用于配音字幕、口播剪辑与音画对齐。"
metadata:
  origin: local-adapter
---

# WhisperX transcription and alignment

Read [official workflow and dependency notes](references/official.md). Inspect the available Python environment, device and memory. Choose a compatible installed model; avoid a new large model download when an existing one meets the task.

Separate three operations: speech recognition produces text; language-specific forced alignment estimates word boundaries; optional diarization assigns speakers. Run only the requested operations. Set or inspect the recognized language before choosing the alignment model. Diarization does not identify a person's real-world identity.

Use the official CLI for ordinary transcript/subtitle exports. Use the Python API when editing intermediate segments or building a word-timed animation. Align corrected text only after checking that it matches the actual spoken words. Preserve original segments and report edits.

Keep source-trim and timeline offsets explicit. Missing timestamps, punctuation, numbers, overlapping voices and music require review; do not invent word times or promise millisecond accuracy because timestamps use milliseconds. Convert seconds into the requested subtitle format and keep cues ordered, readable and within the media duration.

Listen near uncertain words and check the first, middle and final cues against the media. Deliver transcript, word timings, requested SRT/VTT/JSON files and model/language settings. State whether alignment and speaker labeling actually ran.
