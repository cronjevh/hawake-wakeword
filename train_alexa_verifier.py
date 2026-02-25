#!/usr/bin/env python3
"""
Train a voice-specific verifier for the built-in OpenWakeWord "Alexa" model.

Use ~20 (or more) short recordings of the actual end-users saying "Alexa".
Only those voices will be accepted as activations; everyone else is rejected.

Requirements:
- Positive clips: WAV of the enrolled users saying "Alexa". Must be 16 kHz, 16-bit, mono
  (use --convert to auto-resample from other formats, e.g. phone recordings).
- Negative clips: WAV of other speech or background (no "Alexa"). ~5–10 clips is enough.

Usage:
  python train_alexa_verifier.py --positive_dir path/to/alexa_recordings --negative_dir path/to/other_speech
  python train_alexa_verifier.py --positive_dir ./my_alexa_clips --negative_dir ./other_speech --output alexa_verifier.pkl
  python train_alexa_verifier.py --positive_dir ./clips --negative_dir ./other --convert   # resample to 16k mono
"""

import argparse
import sys
import tempfile
from pathlib import Path

# Add openwakeword to path when run from repo root
REPO_ROOT = Path(__file__).resolve().parent
OWW_PATH = REPO_ROOT / "openwakeword"
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(OWW_PATH) not in sys.path:
    sys.path.insert(0, str(OWW_PATH))

import openwakeword
from openwakeword.custom_verifier_model import train_custom_verifier

TARGET_SR = 16000


def collect_wavs(dir_path: Path) -> list[Path]:
    """Return list of .wav paths in directory (non-recursive)."""
    if not dir_path.is_dir():
        return []
    return sorted(dir_path.glob("*.wav"))


def convert_to_16k_mono(wav_paths: list[Path], out_dir: Path) -> list[Path]:
    """Resample WAVs to 16 kHz mono 16-bit; write to out_dir. Returns paths to converted files."""
    import soundfile as sf
    import numpy as np

    out_dir.mkdir(parents=True, exist_ok=True)
    out_paths = []
    for p in wav_paths:
        data, sr = sf.read(str(p), dtype="float32")
        if data.ndim == 2:
            data = data.mean(axis=1)
        if sr != TARGET_SR:
            import librosa
            data = librosa.resample(data, orig_sr=sr, target_sr=TARGET_SR)
        # 16-bit PCM
        data = (np.clip(data, -1.0, 1.0) * 32767).astype(np.int16)
        out_file = out_dir / p.name
        sf.write(str(out_file), data, TARGET_SR, subtype="PCM_16")
        out_paths.append(out_file)
    return out_paths


def main():
    parser = argparse.ArgumentParser(
        description="Train a voice-specific verifier for the Alexa wake word using user recordings."
    )
    parser.add_argument(
        "--positive_dir",
        type=Path,
        required=True,
        help="Folder of WAVs: enrolled users saying 'Alexa' (16 kHz, 16-bit mono). ~20 recommended.",
    )
    parser.add_argument(
        "--negative_dir",
        type=Path,
        required=True,
        help="Folder of WAVs: other speech or background, no 'Alexa' (16 kHz, 16-bit mono). ~5–10 clips.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("alexa_verifier.pkl"),
        help="Output path for the verifier model (default: alexa_verifier.pkl).",
    )
    parser.add_argument(
        "--model_name",
        type=str,
        default="alexa",
        help="OpenWakeWord model name (default: alexa).",
    )
    parser.add_argument(
        "--convert",
        action="store_true",
        help="Convert clips to 16 kHz mono 16-bit (e.g. for phone recordings). Writes to a temp dir.",
    )
    args = parser.parse_args()

    positive_paths = collect_wavs(args.positive_dir)
    negative_paths = collect_wavs(args.negative_dir)

    if args.convert:
        with tempfile.TemporaryDirectory(prefix="alexa_verifier_") as tmp:
            tmp = Path(tmp)
            pos_dir, neg_dir = tmp / "positive", tmp / "negative"
            positive_paths = convert_to_16k_mono(positive_paths, pos_dir)
            negative_paths = convert_to_16k_mono(negative_paths, neg_dir)
            positive = [str(p) for p in positive_paths]
            negative = [str(p) for p in negative_paths]
        print("Converted all clips to 16 kHz mono.")
    else:
        positive = [str(p) for p in positive_paths]
        negative = [str(p) for p in negative_paths]

    if len(positive) < 3:
        print(
            "Error: Need at least 3 positive clips (users saying 'Alexa'). "
            f"Found {len(positive)} in {args.positive_dir}."
        )
        sys.exit(1)
    if len(negative) < 1:
        print(
            "Error: Need at least 1 negative clip (other speech, no 'Alexa'). "
            f"Found {len(negative)} in {args.negative_dir}."
        )
        sys.exit(1)

    print(f"Positive clips (say 'Alexa'): {len(positive)}")
    print(f"Negative clips (other speech): {len(negative)}")
    print(f"Output: {args.output}")
    print("Training verifier (this may take a minute)...")

    train_custom_verifier(
        positive_reference_clips=positive,
        negative_reference_clips=negative,
        output_path=str(args.output),
        model_name=args.model_name,
    )

    print()
    print("Done. Use the verifier with OpenWakeWord like this:")
    print()
    print("  import openwakeword")
    print('  model = openwakeword.Model(')
    print('      wakeword_models=["alexa"],')
    print(f'      custom_verifier_models={{"alexa": "{args.output.resolve()}"}},')
    print("      custom_verifier_threshold=0.1,")
    print('      inference_framework="onnx",  # or "tflite"')
    print("  )")
    print("  # Then use model.predict(audio_chunk) as usual.")
    print()
    print("Only when the base Alexa model fires AND the verifier accepts will the score be high.")


if __name__ == "__main__":
    main()
