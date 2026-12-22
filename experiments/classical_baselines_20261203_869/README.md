# Classical baselines on the baseline corpus

SVM, k-NN, nearest centroid, MLP and CNN from `src/training/classical_baselines.py` (commit `78d5e0d`), trained on `datasets/train/` (869 samples from 85 originals, byte-identical to `f292d11:datasets.zip`), scored on the archive's 8,708 complete test images and on the 8,707 that `run_20260630_235356` saw. Seeds 0–4 for MLP and CNN.

```bash
.venv/bin/python -I experiments/classical_baselines_20261203_869/rescore.py "$PWD/src/training/classical_baselines.py" "$PWD" "$PWD/experiments/classical_baselines_20261203_869"
.venv/bin/python -I experiments/classical_baselines_20261203_869/analyse.py "$PWD" "$PWD/experiments/classical_baselines_20261203_869"
```

`rescore_8707.json` holds every metric on both sets and the epochs per seed; `predictions.npz` the test paths, labels and predictions. `analyse.py` prints accuracy, recall range, Wilson intervals, McNemar against ISL and accuracy without the six test-split training originals.
