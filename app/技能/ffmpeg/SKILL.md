---
name: ffmpeg
description: "用 FFmpeg 与 ffprobe 编码、转封装、拼接、缩放、抽帧、混音和导出视频。用于把动画帧与声音合成成片并验证时长、帧率和音轨。"
metadata:
  origin: local-adapter
---

# FFmpeg media delivery

Read [official command patterns](references/official.md). Probe inputs and inspect the installed build's codecs and filters before constructing commands. Preserve source files and choose a distinct destination.

Plan stream selection with explicit `-map` when multiple video, audio, subtitle or attachment streams exist. Input options belong before their `-i`; output codec and filter options apply to the following output. Use argument arrays or shell-native safe quoting for paths.

Use stream copy only when container, codecs and intended edits allow it. Scaling, compositing, burned-in subtitles and accurate non-keyframe edits require encoding. Distinguish frame-sequence input rate from output rate: setting an output rate cannot fix an incorrect input timeline.

Choose the container, resolution, frame rate, codec, pixel format, audio layout and loudness target from the destination requirements. For ordinary compatible MP4, consider H.264, yuv420p, AAC and faststart. Use a format supporting alpha when transparency is requested; normal yuv420p H.264 MP4 cannot preserve it.

Use `-shortest` only when cutting to the shorter input is intended. For measured loudness delivery, use an analysis pass and then measured normalization; do not claim a target was reached from command options alone.

After export, probe the actual streams and duration, decode-check, sample meaningful frames and listen at starts, cuts and endings. Report observed properties and any mismatch, not merely requested encoder settings.
