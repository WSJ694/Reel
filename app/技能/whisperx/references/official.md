# Official workflow

Checked 2026-12-12:

- https://github.com/m-bain/whisperX
- https://github.com/m-bain/whisperX/blob/main/pyproject.toml
- https://github.com/m-bain/whisperX/blob/main/whisperx/alignment.py

The inspected project declares Python >=3.10 and <3.14. Recheck current package requirements and the platform-specific PyTorch/CUDA instructions when creating an environment. Use FFmpeg for media decoding when required by the input. Model weights are additional runtime downloads.

CPU CLI example, after installation in the chosen environment:

```text
whisperx audio.wav --device cpu --compute_type int8 --output_dir subtitles --output_format all
```

Core Python flow from the official README:

```python
import whisperx

device = 'cpu'
audio = whisperx.load_audio('audio.wav')
model = whisperx.load_model('small', device, compute_type='int8')
result = model.transcribe(audio, batch_size=4)
aligner, metadata = whisperx.load_align_model(
    language_code=result['language'], device=device
)
aligned = whisperx.align(
    result['segments'], aligner, metadata, audio, device,
    return_char_alignments=False,
)
```

This estimates word boundaries; it does not guarantee a fixed temporal error. Diarization uses a separate pipeline and can require Hugging Face access and model terms. Obtain credentials through the normal credential mechanism only when diarization is requested, never embed them in transcripts or source.
