# reef-video-mapper

Turn underwater video from recreational dives (GoPro, Insta360) into metric 3D point clouds of coral reefs: clouds people can explore in a browser and robots can navigate with.

> **Status:** early development. Nothing runs end to end yet.

## What it will do

1. Take the **Recordings** from a **Survey** (one dive), from any GoPro or Insta360 (360° footage as exported equirectangular `.mp4`).
2. Automatically keep only the **Usable Segments**: reef in view, sharp, not open water.
3. Reconstruct a **Survey Cloud** using a fork of [DeepReefMap](https://github.com/eceo-epfl/deepreefmap).
4. Give it **Metric Scale** from scuba cylinders that appear in the footage, falling back to a learned depth estimate.
5. Align Survey Clouds from repeat dives into a **Site Cloud**, with every point keeping its **Survey Tag**.
6. Export LAS/LAZ (raw point cloud with colour and coral-type labels) and publish to a Potree web viewer.

Terms in **bold** are defined in [CONTEXT.md](CONTEXT.md). Design decisions are recorded in [docs/adr/](docs/adr/).

## Where it runs

Heavy processing runs as Slurm jobs on the NUS SoC Compute Cluster, in plain `uv` environments: no containers (see [ADR 0002](docs/adr/0002-bare-venvs-on-soc-cluster.md)).

## Licence

Apache-2.0. Some optional model weights used by the reconstruction backends carry their own non-commercial research licences; this project is non-commercial.
