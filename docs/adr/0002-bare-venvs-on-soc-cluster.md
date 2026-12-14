# Run on the NUS SoC cluster with bare uv venvs, no containers

Heavy processing runs as Slurm jobs on the NUS SoC Compute Cluster (`xlogin`), in plain `uv`-managed Python environments. Docker, Apptainer and Podman are all unusable there: AppArmor blocks user namespaces (checked 25 Jul 2026). The usual advice to "use Apptainer instead of Docker on HPC" does not apply to this cluster, so don't add container recipes in the hope of running them there.

## Consequences

- The GPU partition has a 3-hour walltime cap (`gpu-long` allows 3 days but costs more fairshare), so every pipeline stage must be resumable from what it has already written to disk.
- The login node caps users at 64 processes: installs and heavy work must happen inside `srun`/`sbatch`.
