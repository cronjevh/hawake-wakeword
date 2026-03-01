# HAwake WakeWord Training

Custom OpenWakeWord training pipeline for generating wake word models compatible with [HAwake Android](https://play.google.com/store/apps/details?id=com.baer.hawake).

## Quick Start (One-Liner)

### Windows (PowerShell)
```powershell
git clone https://github.com/IT-BAER/hawake-wakeword.git; cd hawake-wakeword; .\install.ps1
```

### Windows (CMD)
```cmd
git clone https://github.com/IT-BAER/hawake-wakeword.git && cd hawake-wakeword && install.bat
```

### Linux/macOS
```bash
git clone https://github.com/IT-BAER/hawake-wakeword.git && cd hawake-wakeword && chmod +x install.sh && ./install.sh
```

The setup script automatically:
- Creates a virtual environment
- Detects GPU and verifies CUDA kernel compatibility
- Installs appropriate PyTorch version (GPU or CPU)
- Installs all dependencies
- Downloads Room Impulse Responses for audio augmentation
- Downloads background audio data (~500MB–1GB) for training
- Launches the WebUI at http://localhost:8501

**Note:** First-time setup downloads ~1-2 GB of required training data and may take 10-20 minutes.

> **Optional:** For best training quality, download the full feature file (~16GB) separately:
> ```bash
> curl -L -o openwakeword_features_ACAV100M_2000_hrs_16bit.npy https://huggingface.co/datasets/davidscripka/openwakeword_features/resolve/main/openwakeword_features_ACAV100M_2000_hrs_16bit.npy
> ```
> Or run the install/download with the flag enabled:
> ```bash
> HAWAKE_DOWNLOAD_LARGE_FEATURES=1 ./install.sh
> ```

## Uninstall

### Windows (PowerShell)
```powershell
.\uninstall.ps1
```

### Windows (CMD)
```cmd
uninstall.bat
```

### Linux/macOS
```bash
./uninstall.sh
```

### Options
| Flag | Description |
|------|-------------|
| `--full` | Also remove downloaded TTS models (~200MB) |
| `--keep-venv` | Keep the virtual environment |
| `-y` | Skip confirmation prompts |

Example full cleanup:
```bash
./uninstall.sh --full -y
```

## Features

- **Streamlit WebUI** - Easy-to-use interface for training custom wake words
- **ONNX Opset 11** - Default opset for Android 8+ compatibility (selectable in WebUI)
- **Piper TTS** - High-quality synthetic voice generation
- **Auto-Patching** - Automatic IR version and attribute fixes for ONNX Runtime 1.14.0

## Requirements

- Python 3.11+ (Linux/WSL: use 3.11; Python 3.12 lacks piper-phonemize manylinux wheels and requires a source build)
- CUDA (optional, for GPU acceleration)
- ~10GB disk space (training data + models)

## Manual Setup

If you prefer manual installation:

### 1. Clone and Setup

```bash
git clone https://github.com/IT-BAER/hawake-wakeword.git
cd hawake-wakeword
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. Download Training Data

```bash
python download_data.py     # Background audio (AudioSet, FMA)
python download_rirs.py     # Room impulse responses
```

### 3. Start WebUI

```bash
# Windows
.\run_webui.ps1

# Or directly
streamlit run app.py
```

### 4. Train a Wake Word

1. Enter your wake word (e.g., "hey jarvis")
2. Click **Generate Preview** to hear pronunciation
3. Adjust spelling if needed for correct pronunciation
4. Click **Start Training**
5. Download the resulting `.onnx` model

## Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| Target Opset | 11 | ONNX opset version (11 required for HAwake) |
| Number of Examples | 5000 | Synthetic training samples |
| Training Steps | 5000 | Model training iterations |
| False Activation Penalty | 1500 | Reduces false positives |

## Training for "Alexa" (or other custom phrases)

This repo can train an OpenWakeWord model for any phrase, including **"Alexa"** (useful when end-users are already used to that wake word).

- **WebUI:** Enter `Alexa` in **Target Wakeword**, optionally click **Generate Preview** to check TTS pronunciation, then **Start Training**.
- **CLI:** `train_local.py` is preconfigured for `Alexa`. Run `python train_local.py` (or change `target_word` in the file for another phrase).

### Alexa with British English Female voice only (Piper)

To train **"Alexa"** using only the **British English Female** Piper voice (e.g. for consistent accent):

1. **Download the Piper voice** (one-time):
   ```bash
   python download_piper_voice.py en_GB-alba-medium
   ```
   List other voices: `python download_piper_voice.py --list`

2. **Train via WebUI:** Enter `Alexa` in **Target Wakeword**, set **Piper voice (optional)** to `en_GB-alba-medium`, then **Start Training**.

3. **Train via CLI** using the example config (run from repo root):
   ```bash
   python download_piper_voice.py en_GB-alba-medium
   python openwakeword/openwakeword/train.py --training_config openwakeword/examples/alexa_en_gb_female.yml --generate_clips --train_model
   ```
   Ensure `mit_rirs`, `audioset_16k`/`fma`, and `validation_set_features.npy` exist (e.g. run `install.ps1` or `download_data.py` and `download_rirs.py` first).

Edit `train_local.py` to adjust:
- `target_word` - Your wake word (e.g. `'Alexa'`)
- `number_of_examples` - Training sample count (more = often better; try 5000+)
- `number_of_training_steps` - Training iterations
- `false_activation_penalty` - Higher values reduce false positives

## Zero detections on your users’ voice (e.g. “Alexa”)

If the **pre-trained Alexa model gives no detections** when your end-users say “Alexa” (or your custom-trained model is worse than the pre-trained one), the verifier cannot help — it only runs *after* the base model fires. The supported approach is to **train a custom wake word model and include the users’ own recordings** as positive training data so the model learns to fire on their voice. This path is implemented and viable in the current codebase.

1. **Record ~20 short WAVs** of the target users saying “Alexa” (any sample rate; the pipeline will convert to 16 kHz mono).
2. Put them in a folder, e.g. `alexa_recordings/`.
3. In `train_local.py` set:
   - `user_recordings_dir = Path("alexa_recordings")`  (or the full path to that folder).
4. Run the usual pipeline:
   ```bash
   python train_local.py
   ```
   Step 1 (Generate Clips) will create TTS “Alexa” clips and **copy your user WAVs** into the positive training set. The model is then trained on both synthetic and real recordings, so it learns to detect your users’ way of saying “Alexa”. Use the resulting `my_custom_model/Alexa.onnx` (or the path shown in the script) in HAwake or your app.

| Item | Notes |
|------|--------|
| **Folder** | Any path; set `user_recordings_dir` in `train_local.py`. Relative paths are relative to the repo root. |
| **Format** | `.wav` files; other sample rates/channels are resampled to 16 kHz mono automatically. |
| **Count** | ~20 clips (e.g. 10 per person) is a good start; more can help. |

## Voice-specific “Alexa” with a verifier (only if the base model already fires)

Use a **custom verifier** only when the built-in (or your custom) Alexa model **already gives detections** and you want to **restrict** activation to a few specific people. If you get **zero detections** on your users, use the approach above (user recordings in training) instead.

1. Record ~20 clips of users saying “Alexa” and 5–10 clips of other speech (no “Alexa”).
2. Train the verifier:
   ```bash
   python train_alexa_verifier.py --positive_dir path/to/alexa_recordings --negative_dir path/to/other_speech --output alexa_verifier.pkl
   ```
   Use `--convert` if clips are from a phone (resample to 16 kHz mono).
3. Load model with verifier: `Model(wakeword_models=["alexa"], custom_verifier_models={"alexa": "alexa_verifier.pkl"}, ...)`. High score only when the detector fires **and** the verifier accepts the voice.

## Integration with HAwake Android

After training, copy your model to HAwake:

```bash
# Copy to HAwake Android assets
cp my_model/my_wake_word.onnx /path/to/hawake-android/app/src/main/assets/
```

Or upload via the HAwake app's "Manage Wake Words" dialog.

## ONNX Compatibility

Models are exported with:
- **Selected Opset** (default 11) - Best Android 8+ compatibility
- **IR Version 7** - Required for ONNX Runtime 1.14.0
- **No `allowzero`** - Attribute removed from Reshape nodes

Verify with:
```bash
python check_opset.py my_model.onnx
```

## Project Structure

```
├── app.py                     # Streamlit WebUI
├── train_local.py             # CLI training script
├── train_alexa_verifier.py    # Voice-specific verifier from user recordings (Alexa)
├── check_opset.py             # ONNX version checker
├── convert_models.py          # Opset conversion utility
├── merge_models.py            # Merge embedding + classifier
├── openwakeword/              # OpenWakeWord library (modified)
│   └── openwakeword/
│       ├── train.py       # Training logic
│       └── resources/
│           └── models/    # Base feature extraction models
└── piper-sample-generator/ # TTS for synthetic audio
```

## Troubleshooting

### Getting it running (errors and missing deps)

If training fails with import or runtime errors:

1. **Full install (recommended):** From repo root run `.\install.ps1` (Windows) or `./install.sh` (Linux/macOS). This installs dependencies, patches speechbrain for torchaudio 2.10+, and downloads RIRs and background data.

2. **Python 3.14:** The project works with Python 3.14. You may need:
   - `pip install pkg-resources-backport` (for `pronouncing`)
   - `pip install "torchvision>=0.24"` (for `torchmetrics` / `VGG16_Weights`)
   - After installing speechbrain, run `python patch_speechbrain.py` for torchaudio 2.10+.

3. **Piper TTS (synthetic samples):** Ensure `piper-tts` and `pathvalidate` are installed (`pip install piper-tts pathvalidate`). The Piper CLI is used as `python -m piper`; if you see "No module named piper", install piper-tts.

4. **Missing RIR/background dirs:** Training will still run if `mit_rirs`, `audioset_16k`, or `fma` are missing; those paths are skipped with a warning. For best quality, run the install script or `download_data.py` and `download_rirs.py`.

5. **scipy / acoustics:** On scipy 1.17+, `sph_harm` was removed; the openwakeword data module includes a compatibility shim. If you see `cannot import name 'sph_harm'`, ensure you have the latest openwakeword (editable install).

### GPU Issues

| Issue | Solution |
|-------|----------|
| GPU detected but "no kernel image" | Very new GPU (e.g., RTX 50 series). Use "Force CPU Mode" checkbox in WebUI |
| Training fails on GPU | Enable "Force CPU Mode" in WebUI sidebar |
| CUDA not available | Use the **.venv312** env (Python 3.12 + PyTorch cu118). Run `.\run_webui.ps1` — it prefers .venv312 when present. Or activate .venv312 and run `streamlit run app.py`. |
| Wrong GPU detected | Set `CUDA_VISIBLE_DEVICES=0` environment variable |

**Older GPUs (e.g. GeForce GTX 1050 Ti):** Pascal and older cards work best with PyTorch’s **CUDA 11.8** build (`cu118`), which has lower driver requirements and is well tested. Use Python 3.11 or 3.12 (PyTorch does not ship CUDA wheels for 3.14 yet). Create a venv with 3.12, then:
`pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118`
Ensure your NVIDIA driver is **≥ 520** (Windows). You do not need to install the CUDA Toolkit; the PyTorch wheel includes the runtime.

**Installing dependencies into .venv312 (GPU env):** The main `install.ps1` installs into `.venv` (default Python). When you use `.venv312` for GPU, install the project deps there too:
`.\\.venv312\\Scripts\\pip.exe install -e ./openwakeword -r requirements.txt`
If that fails on **onnxsim** (needs CMake), install the rest without it or install [CMake](https://cmake.org/download/) and retry. You can also install packages one-by-one as `ModuleNotFoundError` appears.

The WebUI has a **"Force CPU Mode"** checkbox under Hardware settings that lets you disable GPU even if one is detected. This is useful for:
- Very new GPUs that don't have PyTorch kernels yet
- GPUs with insufficient memory
- Troubleshooting CUDA issues

### Other Issues

| Issue | Solution |
|-------|----------|
| Model crashes on Android | Run `check_opset.py` - must be Opset 11 |
| TTS sounds wrong | Adjust spelling phonetically |
| Low detection accuracy | Increase training examples to 10000+ |

## Credits

- [OpenWakeWord](https://github.com/dscripka/openWakeWord) - Original project
- [Piper](https://github.com/rhasspy/piper) - TTS engine
- [ONNX Runtime](https://onnxruntime.ai/) - Model inference

## License

Apache 2.0 - See [LICENSE](LICENSE) for details.
