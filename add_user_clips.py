"""Add user WAVs from training/alexa8 to alex-monica/positive_train as user_0_1.wav etc."""
from pathlib import Path
import scipy.io.wavfile
import soundfile as sf
import numpy as np

sr_target = 16000
project = Path(__file__).resolve().parent
src_dir = project / "training" / "alexa8"
dest_dir = project / "alex-monica" / "positive_train"
dest_dir.mkdir(parents=True, exist_ok=True)
wavs = sorted(src_dir.glob("*.wav"))
if not wavs:
    print("No WAVs in", src_dir)
    exit(1)
for i, src in enumerate(wavs):
    try:
        data, sr = sf.read(str(src), dtype="float32")
        if data.ndim == 2:
            data = data.mean(axis=1)
        if sr != sr_target:
            import librosa
            data = librosa.resample(data, orig_sr=sr, target_sr=sr_target)
        data = (np.clip(data, -1.0, 1.0) * 32767).astype(np.int16)
        dest = dest_dir / f"user_{i}_{src.stem}.wav"
        scipy.io.wavfile.write(str(dest), sr_target, data)
        print("Added", dest.name)
    except Exception as e:
        print("Skip", src.name, e)
print("Done. Added", len(wavs), "user clips to", dest_dir)
