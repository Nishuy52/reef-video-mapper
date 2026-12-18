#!/bin/bash
# Make sure that the reefmap environment can use a GPU on the cluster.
# Do this job after install.sbatch. Submit it from the repository on the cluster:
#   sbatch scripts/cluster/check_gpu.sbatch
# The nodes xgpe0, xgpe2, xgpe4 and xgpe6 have GPU faults, so this job does not use them.
#SBATCH -J reefmap-check-gpu
#SBATCH -p gpu
#SBATCH -t 0:10:00
#SBATCH --gpus=nv:1
#SBATCH -x xgpe0,xgpe2,xgpe4,xgpe6
#SBATCH -c 2
#SBATCH --mem=8G
#SBATCH -o reefmap-check-gpu-%j.out

set -euo pipefail

# Go to the repository. Set REEFMAP_ROOT if the repository is not in ~/reef-video-mapper.
cd "${REEFMAP_ROOT:-$HOME/reef-video-mapper}"

export PATH="$HOME/.local/bin:$PATH"

nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
uv run --no-sync python - <<'PY'
import torch

assert torch.cuda.is_available(), "torch does not find a CUDA GPU"
print("torch", torch.__version__, "CUDA", torch.version.cuda)
print("GPU", torch.cuda.get_device_name(0))
x = torch.ones(1024, 1024, device="cuda")
print("matmul sum", float((x @ x).sum()))
PY
echo "reefmap GPU check: OK"
