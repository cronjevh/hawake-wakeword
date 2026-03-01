# Complete alex-monica training: augment_clips then train_model.
# Run from repo root. User clips are already in alex-monica/positive_train.
# Usage: .\run_alex_monica_training.ps1

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$py = ".\.venv\Scripts\python.exe"
$train = "openwakeword\openwakeword\train.py"
$config = "my_model.yaml"

if (-not (Test-Path $config)) {
    Write-Host "Writing my_model.yaml..."
    & $py -c @"
import yaml
from pathlib import Path
p = Path('.')
ow = p / 'openwakeword'
with open(ow / 'examples' / 'custom_model.yml') as f:
    c = yaml.safe_load(f)
c['target_phrase'] = ['Alexa']
c['model_name'] = 'alex-monica'
c['n_samples'] = 1000
c['n_samples_val'] = 500
c['steps'] = 1000
c['target_accuracy'] = 0.5
c['target_recall'] = 0.25
c['output_dir'] = str(p / 'alex-monica')
c['max_negative_weight'] = 1500
c['background_paths'] = [str(p / 'audioset_16k'), str(p / 'fma')]
c['false_positive_validation_data_path'] = str(p / 'validation_set_features.npy')
c['rir_paths'] = [str(p / 'mit_rirs')] if (p / 'mit_rirs').exists() else []
if (p / 'openwakeword_features_ACAV100M_2000_hrs_16bit.npy').exists():
    c['feature_data_files'] = {'ACAV100M_sample': str(p / 'openwakeword_features_ACAV100M_2000_hrs_16bit.npy')}
else:
    c['feature_data_files'] = {}
    if 'batch_n_per_class' in c and 'ACAV100M_sample' in c['batch_n_per_class']:
        del c['batch_n_per_class']['ACAV100M_sample']
with open('my_model.yaml', 'w') as f:
    yaml.dump(c, f)
print('Done.')
"@
}

Write-Host "Step 1: Augment clips (compute features)..."
& $py $train --training_config $config --augment_clips --overwrite
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Step 2: Train model..."
& $py $train --training_config $config --train_model
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$onnx = "alex-monica\alex-monica.onnx"
if (Test-Path $onnx) {
    Write-Host "SUCCESS: Model saved to $onnx"
} else {
    Write-Host "Check alex-monica folder for output."
}
