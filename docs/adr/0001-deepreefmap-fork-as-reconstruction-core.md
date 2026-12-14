# Fork DeepReefMap as the reconstruction core

Recordings are turned into point clouds by a fork of DeepReefMap (eceo-epfl/deepreefmap, Apache-2.0), not by classic photogrammetry such as OpenDroneMap/WebODM. DeepReefMap takes video directly, works with learned depth and pose (which holds up better than feature matching in murky, low-texture water) and labels reef classes. Upstream changes are pulled from an `upstream` remote; we keep our own changes small and in separate commits so they can be rebased.

## Considered Options

- **OpenDroneMap / WebODM**: built for aerial still images; WebODM needs Docker; struggles with the blur, turbidity and repeated textures of underwater video.
- **COLMAP/GLOMAP + OpenMVS**: may come back later as a geometry-only baseline to check accuracy, not as the main path.
