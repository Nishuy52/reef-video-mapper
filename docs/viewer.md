# Show a point cloud in a browser

The viewer is a Potree 1.8.2 page in `viewer/`. The `pages` workflow publishes it on the GitHub Pages website at `https://nishuy52.github.io/reef-video-mapper/`. The point clouds are not on the website. They are COPC files on Hugging Face Datasets.

A COPC file is a LAZ file that keeps the points in an octree. The viewer reads only the nodes that it shows, with HTTP range requests. For this reason, a large cloud starts to show quickly.

## Make a COPC file

Write the LAS file of a Survey Cloud as a COPC file:

```bash
uv run reefmap export-copc survey_cloud.las survey_cloud.copc.laz
```

A cloud of 5 million points takes approximately 40 seconds and 1 GB of memory.

## Publish the COPC file

1. Upload the COPC file to the dataset of the project on Hugging Face Datasets, for example with the `hf` command:

   ```bash
   hf upload --repo-type dataset <user>/<dataset> survey_cloud.copc.laz <site>/<survey>.copc.laz
   ```

2. Add the cloud to `viewer/clouds.json`. Use the `resolve/main` URL of the file:

   ```json
   [
     {
       "name": "<site> <survey>",
       "url": "https://huggingface.co/datasets/<user>/<dataset>/resolve/main/<site>/<survey>.copc.laz",
       "description": "<date and camera>"
     }
   ]
   ```

3. Make a pull request. When the pull request is merged to `main`, the `pages` workflow publishes the new list.

## Show a COPC file that is not in the list

Add `?cloud=` and the URL of the file to the address of the viewer:

```text
https://nishuy52.github.io/reef-video-mapper/?cloud=https://huggingface.co/datasets/<user>/<dataset>/resolve/main/<file>.copc.laz
```

The server of the file must accept range requests and cross-origin requests. Hugging Face does both.

## Examine the viewer on your computer

1. Download the [Potree 1.8.2 release](https://github.com/potree/potree/releases/tag/1.8.2) and extract it.
2. Copy the files in `viewer/` to a new directory.
3. Copy the `build` and `libs` directories of the release to `potree/` in the new directory.
4. Serve the directory with an HTTP server that accepts range requests. The `http.server` module of Python does not accept range requests.

## Start GitHub Pages

Do this one time. In the settings of the repository, go to **Pages**. Set **Source** to **GitHub Actions**.
