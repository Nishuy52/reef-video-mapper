# Show point clouds in the browser from COPC files

The browser viewer reads COPC files (`.copc.laz`). A COPC file is a LAZ 1.4 file that keeps the points in an octree. `reefmap export-copc` makes the octree in Python and writes the nodes with copclib. Potree 1.8.2 shows the file. The viewer is on GitHub Pages, and the COPC files are on Hugging Face Datasets.

## Consequences

- One file holds one cloud. The viewer reads only the nodes that it shows, with HTTP range requests. For this reason, a large cloud starts to show quickly.
- A COPC file is also a correct LAZ file. LiDAR tools and robot tools can read it without the viewer.
- The server of a COPC file must accept range requests and cross-origin requests. Hugging Face does both.
- The project keeps its own octree code. Each depth keeps one point in each cell of a 128 × 128 × 128 grid of its cube.

## Considered Options

- **PotreeConverter and the Potree 2.0 format**: The releases of PotreeConverter are only for Windows. On Linux, you must build it from the source code with TBB. The format has three files for each cloud, and other tools do not read it.
- **PDAL or untwine to write COPC**: These tools write a better sample, but they are not on PyPI. Containers do not operate on the cluster, and the project uses only uv environments (ADR 0002).
- **A full LAZ file without an octree**: The browser must download the full file before it shows the cloud.
