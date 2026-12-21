# Video render repo

Renders Kawari's stickman/parenting videos on GitHub Actions runners,
which are much faster than the local Muse VM for ffmpeg assembly and
Code Engine frame rendering.

## How it works

1. Each video project lives in `projects/<name>/` with all its inputs
   (clips, voice-over, music, script) and a `render.py` entry point that
   writes the final MP4 to `projects/<name>/output/`.
2. Dispatch the **Render video** workflow (Actions tab, or via API/CLI)
   with the project name.
3. The workflow installs ffmpeg + Python deps, runs `render.py`, and
   uploads `output/*.mp4` as a workflow artifact.
4. Download the artifact back to the Muse workspace and deliver it.

## Notes

- Public repo = free Actions minutes. Keep real project files in the repo.
- Large inputs: keep clips compressed; GitHub rejects files over 100 MB.
  Use Git LFS only if a single file must exceed that.
- Artifacts are kept 7 days; the delivered copy lives in Muse storage.
