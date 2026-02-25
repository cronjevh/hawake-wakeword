#!/usr/bin/env python3
"""
Download a Piper TTS voice into piper-sample-generator/models/.
Example (British English Female): python download_piper_voice.py en_GB-alba-medium
"""
import argparse
import sys
import urllib.request
from pathlib import Path

# Known voices on Hugging Face rhasspy/piper-voices v1.0.0
# Format: (model_id) -> (subpath under en/ or language)
VOICE_URL_TEMPLATE = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/{path}.onnx"
VOICE_JSON_TEMPLATE = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/{path}.onnx.json"

# Map short names to Hugging Face path (no .onnx)
VOICES = {
    "en_GB-alba-medium": "en/en_GB/alba/medium/en_GB-alba-medium",
    "en_GB-alba-high": "en/en_GB/alba/high/en_GB-alba-high",
    "en_GB-cori-medium": "en/en_GB/cori/medium/en_GB-cori-medium",
    "en_GB-cori-high": "en/en_GB/cori/high/en_GB-cori-high",
    "en_US-libritts_r-medium": "en/en_US/libritts_r/medium/en_US-libritts_r-medium",
}


def main():
    ap = argparse.ArgumentParser(description="Download a Piper TTS voice into piper-sample-generator/models/")
    ap.add_argument("voice", nargs="?", default="en_GB-alba-medium",
                    help="Voice id (e.g. en_GB-alba-medium). Default: en_GB-alba-medium (British English Female)")
    ap.add_argument("--list", action="store_true", help="List known voice IDs and exit")
    args = ap.parse_args()

    if args.list:
        print("Known voices (use as first argument):")
        for vid in sorted(VOICES):
            print(f"  {vid}")
        return 0

    voice_id = args.voice
    if voice_id not in VOICES:
        print(f"Unknown voice: {voice_id}", file=sys.stderr)
        print("Use --list to see known voices.", file=sys.stderr)
        return 1

    base = Path(__file__).parent
    models_dir = base / "piper-sample-generator" / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    out_onnx = models_dir / f"{voice_id}.onnx"
    out_json = models_dir / f"{voice_id}.onnx.json"
    path = VOICES[voice_id]
    url_onnx = VOICE_URL_TEMPLATE.format(path=path)
    url_json = VOICE_JSON_TEMPLATE.format(path=path)

    if out_onnx.exists() and out_json.exists():
        print(f"Voice {voice_id} already present at {out_onnx}")
        return 0

    print(f"Downloading {voice_id}...")
    if not out_onnx.exists():
        urllib.request.urlretrieve(url_onnx, out_onnx)
        print(f"  Saved {out_onnx}")
    else:
        print(f"  ONNX already exists: {out_onnx}")
    if not out_json.exists():
        urllib.request.urlretrieve(url_json, out_json)
        print(f"  Saved {out_json}")
    else:
        print(f"  JSON already exists: {out_json}")
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
