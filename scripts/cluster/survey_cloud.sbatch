#!/bin/bash
# Make a Survey Cloud on the NUS SoC Compute Cluster.
# Submit it from any directory on the cluster:
#   sbatch ~/reef-video-mapper/scripts/cluster/survey_cloud.sbatch <out_dir> <camera_profile> <recording>...
# Relative paths are relative to the directory where you submit the job.
# You can add options after the Recordings, for example --begin 60 --end 900.
# To use a GPU with more memory, add an option to sbatch, for example --gpus=a100-40:1.
# The nodes xgpe0, xgpe2, xgpe4 and xgpe6 have GPU faults, so this job does not use them.
#SBATCH -J reefmap-survey-cloud
#SBATCH -p gpu
#SBATCH -t 3:00:00
#SBATCH --gpus=nv:1
#SBATCH -x xgpe0,xgpe2,xgpe4,xgpe6
#SBATCH -c 8
#SBATCH --mem=48G
#SBATCH -o reefmap-survey-cloud-%j.out

set -euo pipefail

if [ "$#" -lt 3 ]; then
    echo "usage: sbatch survey_cloud.sbatch <out_dir> <camera_profile> <recording>..." >&2
    exit 2
fi
out_dir="$1"
camera_profile="$2"
shift 2

# Use the environment of the repository, but stay in the submit directory.
# Set REEFMAP_ROOT if the repository is not in ~/reef-video-mapper.
project="${REEFMAP_ROOT:-$HOME/reef-video-mapper}"
export PATH="$HOME/.local/bin:$PATH"

nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
# DeepReefMap uses the CPU if torch does not find the GPU. Then the job is too slow, so stop it.
if ! uv run --project "$project" --no-sync python -c "import sys, torch; sys.exit(not torch.cuda.is_available())"; then
    echo "torch does not find the GPU on $(hostname). Submit the job again and exclude this node with -x." >&2
    exit 1
fi
uv run --project "$project" --no-sync reefmap survey-cloud "$@" --camera-profile "$camera_profile" --out "$out_dir"
echo "reefmap survey cloud: OK"
