# Reef Video Mapping

This context changes underwater video from recreational dives into metric 3D point clouds of reefs. People examine the clouds in a web browser. Robots use the clouds to navigate.

## Language

### Capture

**Site**:
A reef area that does not move. Divers can record it one time or many times.
_Avoid_: Location, spot, reef

**Survey**:
One dive at a Site and all the Recordings from that dive. Divers usually follow a different path on each Survey.
_Avoid_: Dive, transect, session

**Recording**:
One video file from one camera, made during a Survey.
_Avoid_: Clip, video, footage

**Source Camera**:
The camera that made a Recording, for example a GoPro or an Insta360. It is possible that the software does not know the model or the lens mode.
_Avoid_: Device, rig

**Usable Segment**:
A continuous part of a Recording that shows the Site clearly, without long parts of open water, sand only or blur. A short gap can stay in it, so that the reconstruction stays continuous.
_Avoid_: Clip, trim, good part

**Virtual View**:
A flat perspective camera that the software cuts from a 360° Recording. Each Virtual View acts as an ordinary Recording.
_Avoid_: Face, slice, crop

### Products

**Survey Cloud**:
A metric point cloud that the software makes from the Recordings of one Survey.
_Avoid_: Model, mesh, scan

**Site Cloud**:
A metric point cloud of one Site. It contains the aligned Survey Clouds of that Site in one frame.
_Avoid_: Merged cloud, master map

**Metric Scale**:
The condition where one unit in a cloud is equal to one metre. Each cloud records the source of its scale and the possible error.
_Avoid_: Real size, scaled

**Level**:
The condition where the +z axis of a cloud points up, opposite to gravity. Each cloud records the source of its up direction: gravity or the shape of the reef.
_Avoid_: Aligned, upright, gravity-aligned

**Scale Reference**:
An object of known size that a Recording shows, for example the scuba cylinder of a buddy diver. The software uses it to set the Metric Scale.
_Avoid_: Scale bar, marker, target

**Survey Tag**:
The identifier of the Survey that each point in a Site Cloud keeps. Users can then filter or compare the Surveys.
_Avoid_: Source ID, layer
