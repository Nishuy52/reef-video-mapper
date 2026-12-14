# Use uv environments on the NUS SoC cluster, without containers

All heavy calculations operate as Slurm jobs on the NUS SoC Compute Cluster (`xlogin`), in `uv` Python environments. The cluster does not let users operate Docker, Apptainer or Podman, because AppArmor blocks user namespaces. Do not add container files for this cluster.

## Consequences

- A job in the `gpu` partition can operate for a maximum of 3 hours. For this reason, each stage must continue from the files that it wrote before it stopped.
- A job in the `gpu-long` partition can operate for a maximum of 3 days, but it uses more fairshare.
- On the login node, each user can operate a maximum of 64 processes. Do installations and heavy work in `srun` or `sbatch` only.
