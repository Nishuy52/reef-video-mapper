# Reef Video Mapping

Turns underwater video from recreational dives into metric 3D point clouds of reefs, for people exploring in a browser and for robots navigating.

## Language

### Capture

**Site**:
A fixed reef location that is mapped one or more times.
_Avoid_: Location, spot, reef

**Survey**:
One dive at a Site, together with every Recording made on it. Divers do not follow the same path from one Survey to the next.
_Avoid_: Dive, transect, session

**Recording**:
One video file from one camera, made during a Survey.
_Avoid_: Clip, video, footage

**Source Camera**:
The physical device that made a Recording (a GoPro or an Insta360). Its model and lens mode are not assumed to be known.
_Avoid_: Device, rig

**Usable Segment**:
A continuous stretch of a Recording that shows the reef clearly enough to reconstruct. It excludes open water, sand-only stretches, close-ups and blur. Segments are found automatically.
_Avoid_: Clip, trim, good part

**Virtual View**:
A flat perspective camera cut out of an equirectangular 360° Recording (exported `.mp4`), so that 360° footage can be handled like ordinary video.
_Avoid_: Face, slice, crop

### Products

**Survey Cloud**:
A metric point cloud reconstructed from the Recordings of a single Survey.
_Avoid_: Model, mesh, scan

**Site Cloud**:
A metric point cloud of a Site, made by registering and fusing several Survey Clouds into one shared frame.
_Avoid_: Merged cloud, master map

**Metric Scale**:
The property that one unit in a cloud equals one real-world metre. Every cloud carries an estimate of how far its scale can be trusted.
_Avoid_: Real size, scaled

**Scale Reference**:
An object of known real-world size that happens to be visible in a Recording (e.g. a scuba cylinder) and is used to set Metric Scale. Nothing is placed on the reef on purpose.
_Avoid_: Scale bar, marker, target

**Survey Tag**:
The identifier of the Survey that every point in a Site Cloud keeps, so dives can be filtered or compared after fusion.
_Avoid_: Source ID, layer
