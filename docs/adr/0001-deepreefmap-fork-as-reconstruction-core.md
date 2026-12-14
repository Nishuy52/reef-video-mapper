# Use a fork of DeepReefMap to make the point clouds

We use a fork of DeepReefMap (eceo-epfl/deepreefmap, Apache-2.0) to change Recordings into point clouds. DeepReefMap reads video directly and finds depth and camera position with learned models. These models work better than feature matches in turbid water with little texture.

## Considered Options

- **OpenDroneMap and WebODM**: These tools are for still images from aircraft. WebODM must have Docker. They do not work well with blur, turbid water and repeated textures.
- **COLMAP and OpenMVS**: We can add them later as a baseline to measure the accuracy. They are not the main path.

## Consequences

- We pull changes from the original project through an `upstream` remote.
- We keep our changes small and in separate commits. This makes a rebase easy.
