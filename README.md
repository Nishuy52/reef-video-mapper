# reef-video-mapper

This software changes underwater video from recreational dives into 3D point clouds of coral reefs. The point clouds have a metric scale. People can examine them in a web browser. Robots can use them to navigate.

> **Status:** This project is new. The full sequence does not operate yet.

## Function

The software does these steps:

1. It reads the Recordings from one Survey. The Recordings can come from any GoPro or Insta360 camera. For 360° Recordings, it uses the equirectangular `.mp4` file that Insta360 Studio exports. It cuts each 360° Recording into Virtual Views.
2. It finds the Usable Segments automatically. A person can change these segments manually.
3. It makes a Survey Cloud with a fork of [DeepReefMap](https://github.com/eceo-epfl/deepreefmap).
4. It sets the Metric Scale from the scuba cylinders that the Recordings show. If the Recordings show no cylinder, it uses a depth model and marks the scale as low confidence.
5. It aligns the Survey Clouds from a Site into one Site Cloud. Each point keeps its Survey Tag. A Survey Cloud with a good Metric Scale can give its scale to the other Survey Clouds.
6. It writes each cloud as a LAS or LAZ file. LiDAR scanners use the same file type. Each point has a colour and a coral class in the LAS `classification` field.
7. It sends the clouds to a Potree web viewer.

The terms in **CONTEXT.md** have one meaning only. Refer to [CONTEXT.md](CONTEXT.md) for these terms. Refer to [docs/adr/](docs/adr/) for the design decisions.

## Location of the work

The NUS SoC Compute Cluster does the calculations. Each stage operates as a Slurm job in a `uv` Python environment. The cluster does not let users operate containers. Refer to [ADR 0002](docs/adr/0002-bare-venvs-on-soc-cluster.md).

A command on a laptop will send the Recordings to the cluster. It will start the Slurm job with `ssh`. Then it will copy the results to the laptop.

## Installation

1. Install [uv](https://docs.astral.sh/uv/).
2. To install the tools for the lint and the tests, do `uv sync`.
3. To install the reconstruction stages, do `uv sync --extra map`. These stages operate only on an NVIDIA GPU with CUDA 12.6.
4. For the cluster, refer to [docs/cluster.md](docs/cluster.md).

## Publication

The project puts the Potree viewer on GitHub Pages. It puts the clouds on Hugging Face Datasets as COPC files. Refer to [docs/viewer.md](docs/viewer.md).

## Text rules

All text in this repository obeys ASD-STE100 Simplified Technical English. Refer to [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

This project uses the Apache-2.0 licence. This project is not commercial. The licences of some optional model weights let you use them only for non-commercial research.
