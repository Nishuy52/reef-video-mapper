#!/bin/bash
# Install the reefmap environment on the NUS SoC Compute Cluster.
# This job uses only CPUs, because an installation does not use a GPU.
# Submit it from the repository on the cluster:
#   sbatch scripts/cluster/install.sbatch
#SBATCH -J reefmap-install
#SBATCH -p normal
#SBATCH -t 1:00:00
#SBATCH -c 8
#SBATCH --mem=16G
#SBATCH -o reefmap-install-%j.out

set -euo pipefail

# Go to the repository. Set REEFMAP_ROOT if the repository is not in ~/reef-video-mapper.
cd "${REEFMAP_ROOT:-$HOME/reef-video-mapper}"

# Home is on NFS. Copy the packages, because NFS does not support hard links well.
export UV_LINK_MODE=copy
export PATH="$HOME/.local/bin:$PATH"

# Install uv 0.13.15 in ~/.local/bin if it is not there. This is the version that made uv.lock.
if ! command -v uv >/dev/null 2>&1; then
    curl -LsSf https://astral.sh/uv/0.13.15/install.sh | sh
fi

uv --version
uv sync --locked --extra map
uv run deepreefmap --help >/dev/null
echo "reefmap install: OK"
