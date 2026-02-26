"""
Patch speechbrain for torchaudio 2.1+ / 2.10+ compatibility.

- torchaudio 2.1+: set_audio_backend() was deprecated/removed.
- torchaudio 2.10+: list_audio_backends() was removed.
This script patches speechbrain to handle both gracefully.
"""

import os
import sys
from pathlib import Path


def find_speechbrain_file():
    """Find speechbrain/utils/torch_audio_backend.py in the current environment."""
    try:
        import speechbrain
        sb_dir = os.path.dirname(speechbrain.__file__)
        target_file = os.path.join(sb_dir, "utils", "torch_audio_backend.py")
        if os.path.exists(target_file):
            return Path(target_file)
    except ImportError:
        pass

    # Fallback: try common venv locations
    script_dir = os.path.dirname(os.path.abspath(__file__))
    venv_path = Path(script_dir) / ".venv" / "Lib" / "site-packages" / "speechbrain" / "utils" / "torch_audio_backend.py"
    if venv_path.exists():
        return venv_path

    return None


def patch_speechbrain():
    target_file = find_speechbrain_file()

    if target_file is None:
        print("[!] speechbrain not found - skipping patch")
        return False

    print(f"[*] Found speechbrain at: {target_file}")

    content = target_file.read_text(encoding='utf-8')
    changed = False

    # Patch 1: list_audio_backends removed in torchaudio 2.10+
    if "list_audio_backends" in content and "getattr(torchaudio" not in content:
        content = content.replace(
            "available_backends = torchaudio.list_audio_backends()",
            "# list_audio_backends removed in torchaudio 2.10+; assume soundfile available\n        available_backends = getattr(torchaudio, \"list_audio_backends\", lambda: [\"soundfile\"])()",
        )
        changed = True

    # Patch 2: set_audio_backend deprecated in torchaudio 2.1+
    if "torchaudio.set_audio_backend(backend)" in content and "Patched for torchaudio" not in content:
        content = content.replace(
            "torchaudio.set_audio_backend(backend)",
            "pass  # Patched for torchaudio 2.1+: set_audio_backend removed",
        )
        changed = True
    if "torchaudio.set_audio_backend(" in content and "pass  # " not in content:
        content = content.replace(
            'torchaudio.set_audio_backend("soundfile")',
            'pass  # Patched for torchaudio 2.1+: set_audio_backend removed',
        )
        changed = True

    if changed:
        target_file.write_text(content, encoding='utf-8')
        print("[OK] Patched speechbrain for torchaudio 2.1+/2.10+ compatibility")
        return True

    if "# Patched for torchaudio" in content or "getattr(torchaudio" in content:
        print("[OK] speechbrain already patched")
        return True

    print("[OK] speechbrain doesn't need patching")
    return True


if __name__ == "__main__":
    success = patch_speechbrain()
    sys.exit(0 if success else 1)

