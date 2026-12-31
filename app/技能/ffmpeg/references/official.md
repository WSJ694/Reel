# Official documentation and commands

Checked 2026-12-12:

- https://ffmpeg.org/ffmpeg.html
- https://ffmpeg.org/ffprobe.html
- https://ffmpeg.org/ffmpeg-filters.html
- https://github.com/FFmpeg/FFmpeg

Commands below assume `ffmpeg` and `ffprobe` exist in PATH. Replace example paths with safely quoted real paths. `-n` prevents overwriting an existing output.

Probe source or final output:

```text
ffprobe -v error -show_format -show_streams -of json input.mp4
```

Frame sequence with a known rate and starting index, plus music:

```text
ffmpeg -n -framerate 30 -start_number 0 -i frames/%06d.png -i audio.wav -map 0:v:0 -map 1:a:0 -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart output.mp4
```

Ensure even image dimensions for yuv420p. The command deliberately does not truncate to the shorter stream; align intended audio and video lengths before delivery or choose explicit duration behavior.

Extract low-rate review frames:

```text
ffmpeg -n -i input.mp4 -vf fps=2 review/%04d.png
```

Decode-check without writing media:

```text
ffmpeg -v error -i output.mp4 -f null -
```

With `%` frame patterns in a Windows batch file, escape `%` appropriately for that shell. Direct PowerShell and process-argument invocation use a single `%`. Confirm encoder availability with `ffmpeg -encoders`; build distributions differ.
