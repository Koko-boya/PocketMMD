# Changelog

## 0.1.0

First public release.

- Renders a vertical 1080x1920, 30 fps MMD video with sound from a PMX model, a song and a VMD dance.
- Includes music sync, IK and physics, toon shading, lip-sync, blinks and eye contact.
- Guides Claude to design a new stage and camera plan for each song.
- Loads its pages in memory instead of from a local web server, so it doesn't need access to `127.0.0.1`, which some sandboxes block.
- Sends a test clip for approval before the full render, then runs automatic quality checks.

Renamed from MMD Shorts Generator. The tools folder is now `~/.pocketmmd` (was `~/.mmd-shorts`) and its environment variable is `POCKETMMD_HOME` (was `MMD_SHORTS_HOME`). If you used the old version, remove the old skill and run setup again.
