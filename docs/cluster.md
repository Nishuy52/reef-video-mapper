# Cluster installation

This procedure installs the reefmap environment on the NUS SoC Compute Cluster. Refer to [ADR 0002](adr/0002-bare-venvs-on-soc-cluster.md) for the reasons.

## Before you start

- You must have an SoC UNIX account with the SoC Compute Cluster service.
- Off campus, you must connect to the SoC VPN.
- Do all heavy work in a Slurm job. On the login node, each user can operate a maximum of 64 processes.

## Procedure

1. Connect to the login node:

   ```bash
   ssh xlogin
   ```

2. Clone the repository with HTTPS. The cluster blocks SSH on port 22 to GitHub.

   ```bash
   git clone https://github.com/Nishuy52/reef-video-mapper.git ~/reef-video-mapper
   cd ~/reef-video-mapper
   ```

3. Submit the install job. This job uses only CPUs.

   ```bash
   sbatch scripts/cluster/install.sbatch
   ```

4. Wait until the job stops. Examine the last line of `reefmap-install-<job>.out`. It must show `reefmap install: OK`.
5. Submit the GPU check job:

   ```bash
   sbatch scripts/cluster/check_gpu.sbatch
   ```

6. Examine the last line of `reefmap-check-gpu-<job>.out`. It must show `reefmap GPU check: OK`.

## Update

1. Do `git pull` in `~/reef-video-mapper`.
2. Do steps 3 to 6 of the procedure again.

## Make a Survey Cloud

1. Put the Recordings of one Survey on the cluster, for example in `~/reef-data/<site>/<survey>/`.
2. Submit the Survey Cloud job. Give the output directory, the camera profile and the Recordings in their sequence:

   ```bash
   sbatch ~/reef-video-mapper/scripts/cluster/survey_cloud.sbatch ~/reef-runs/<survey> gopro_hero_10 ~/reef-data/<site>/<survey>/GX010001.MP4
   ```

3. To use only a part of the Recordings, add `--begin` and `--end` in seconds after the Recordings.
4. Examine the last line of `reefmap-survey-cloud-<job>.out`. It must show `reefmap survey cloud: OK`.
5. Copy `~/reef-runs/<survey>/survey_cloud.las` to your computer. Open it in CloudCompare.

The job stops after 3 hours. For a long Survey, make more than one Survey Cloud with `--begin` and `--end`.

The units of the Survey Cloud are not metres yet. A later step adds the Metric Scale.

The Survey Cloud is level: its +z axis points up. `survey_cloud.json` tells the source of the up direction:

- `gravity`: the gravity sensor of the camera gave the up direction. GoPro Recordings have gravity values.
- `geometry`: the shape of the reef and the positions of the cameras gave the up direction. This estimate is not correct on a wall or a steep slope.

`survey_cloud.json` also gives the rotation from the DeepReefMap coordinates to the level coordinates. To turn the camera poses in `deepreefmap/mapping_outputs.npz` to the level coordinates, multiply each pose by the rotation on the left side. In Python, the level pose is `level_pose[:3, :] = rotation @ pose[:3, :]` for each 4 × 4 pose in `poses_w_c`.

## Find the Usable Segments

This step does not use a GPU. Do it in a CPU job, because on the login node each user can operate only 64 processes.

1. Submit the job:

   ```bash
   sbatch -p normal -t 1:00:00 -c 4 --mem=8G --wrap "$HOME/.local/bin/uv run --project $HOME/reef-video-mapper --no-sync reefmap usable-segments $HOME/reef-data/<site>/<survey>/GX010001.MP4 --out segments.json"
   ```

   The job does not find `uv` on the `PATH`. For this reason, the command gives the full path of `uv`.

2. Examine `segments.json`. Each item in `segments` has the `begin` and `end` time of a Usable Segment in seconds.
3. Give these times to the Survey Cloud job with `--begin` and `--end`.

The limits that classify the frames are first estimates. The `frames` list in `segments.json` gives the scores of each sampled frame, so that you can examine the limits.

## Use an Insta360 Recording

DeepReefMap does not read a 360° Recording. Cut it into Virtual Views first.

1. Export the Recording from Insta360 Studio as an equirectangular `.mp4` file.
2. Put the file on the cluster, for example in `~/reef-data/<site>/<survey>/`.
3. Submit a CPU job that cuts the Virtual Views:

   ```bash
   sbatch -p normal -t 3:00:00 -c 8 --mem=16G --wrap "$HOME/.local/bin/uv run --project $HOME/reef-video-mapper --no-sync reefmap virtual-views $HOME/reef-data/<site>/<survey>/VID_360.mp4 --out $HOME/reef-views/<survey>"
   ```

   The job does not find `uv` on the `PATH`. For this reason, the command gives the full path of `uv`.

4. Go to the output directory. DeepReefMap reads the camera profile from `camera_profiles/` in this directory.

   ```bash
   cd ~/reef-views/<survey>
   ```

5. Submit one Survey Cloud job for each Virtual View. Use the camera profile `virtual_view`:

   ```bash
   sbatch ~/reef-video-mapper/scripts/cluster/survey_cloud.sbatch ~/reef-runs/<survey>-yaw000 virtual_view VID_360_yaw000_pitch-30.mp4
   ```

The default views look to the front, the left, the right and the back at 30° down, and straight down. Each Virtual View is 1376 × 768 pixels with a horizontal field of view of 90°. This is the size that DeepReefMap uses, so DeepReefMap does not change the shape of the frames.
