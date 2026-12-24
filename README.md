# PocketMMD

**Turn a model, a song and a dance into an MMD video, vertical or any shape you like, even from your phone.**

PocketMMD is an AI skill, made for Claude and usable with other assistants that can run code. It takes a PMX model, a song and an existing VMD dance, and renders a MikuMikuDance video with sound: 9:16 for Shorts, Reels or TikTok by default, or 16:9, 1:1, 4:5 or any other ratio, at the length you ask for. You don't need a PC, a GPU or MMD itself: the work happens in the assistant's own code workspace, such as Claude's code execution, ChatGPT's workspace on the web or Gemini's task workspace.

## Two editions

| | Web edition (`skills/pocketmmd`) | PC edition (`skills/pocketmmd-blender`) |
|---|---|---|
| Runs in | The AI's code workspace (Claude, ChatGPT, Gemini) | Your own Blender, driven by Claude Code through [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) |
| Needs | Just a phone and a subscription | A PC with Blender 4.2+, the MMD Tools add-on, MCP for Blender and ffmpeg |
| Renderer | three.js on the CPU, about 2 s per frame | Blender Eevee (or Cycles) on your GPU, much faster |
| Max quality | 1080p | 1080p, 1440p, 4K |
| You can watch | Test clip and stills | The scene being built live in your Blender window |

Both take the same files and options, and design a new stage and camera for each song.

## What you bring

| File | Notes |
|---|---|
| Model `.zip` | A `.pmx` with its textures and readme |
| Song | mp3, wav or m4a |
| Dance `.vmd` | Made for that song. If you don't have one, Claude looks for one and links the creator's page |

## Options

All optional. Mention them in your message, or leave them out for the defaults.

| Option | Default | Choices |
|---|---|---|
| Aspect ratio | 9:16 (Shorts, Reels, TikTok) | 16:9 (YouTube), 1:1, 4:5 (feed posts), or any `W:H` |
| Duration | Up to 30 s from the start of the dance | Any length, a chosen part of the song, or the full dance. Never longer than the dance itself |
| Camera style | Shots planned around the dance and beat | Slow orbits, hard punch-ins, low angles, long takes... |
| Look | An original stage for the song and character | A place, palette, motif or vibe |

Videos render at 1080 px on the short side: 1080x1920 for 9:16, 1920x1080 for 16:9, 1080x1080 for 1:1, 1080x1350 for 4:5.

## What it does

- Syncs the dance to the music
- Runs IK, hair and cloth physics, and toon shading
- Designs an original stage for each song and character
- Plans the camera around the dance
- Adds lip-sync, blinks, winks and eye contact
- Sends a short test clip for your OK, then renders and checks the full video

## Install

Download `pocketmmd.skill` from the [Releases page](../../releases).

- **Claude app:** upload the file in the Skills section of your settings. Code execution must be on.
- **Claude Code:** copy `skills/pocketmmd` from this repository to `~/.claude/skills/pocketmmd`.
- **ChatGPT, Gemini and other assistants:** PocketMMD is a standard `SKILL.md` skill folder. Where skills are supported, add it there. Otherwise, upload `pocketmmd.skill` (a zip) in a chat that can run code and ask the assistant to unzip it and follow `pocketmmd/SKILL.md`. The workspace must be able to install npm and pip packages and run ffmpeg and Chrome (see Requirements).

### PC edition (Blender)

1. Install [Blender](https://www.blender.org/download/) 4.2 or newer and [ffmpeg](https://ffmpeg.org/download.html).
2. Copy `skills/pocketmmd-blender` to `~/.claude/skills/pocketmmd-blender`.
3. Set up [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) (formerly blender-mcp): install [uv](https://docs.astral.sh/uv/), then run `uvx mcp-for-blender setup`. It adds the MCP server to Claude Code and installs the Blender add-on. Or do it by hand: `claude mcp add blender -- uvx mcp-for-blender` and `uvx mcp-for-blender install-addon`.
4. Ask Claude to run the skill's setup check. It finds Blender, installs the Python libraries and tells you how to add MMD Tools (`blender -c extension install -s -e mmd_tools`).
5. Open a new empty Blender file, press `N` in the 3D view, open the **MCP for Blender** tab, click **Connect to MCP server**, and ask Claude for your video.

Claude builds the scene live in your Blender through MCP. Physics baking and rendering run in the background with `blender -b`, so your Blender window stays usable.

## Use

Attach your files and say:

> Make a vertical MMD Short with this model and song.

Or pick a shape and length:

> Make a 16:9 YouTube video of the full dance.
>
> Make a 15-second square clip of the chorus.

Describe the look you want, or leave it open and get a new idea each time.

## Requirements

The assistant needs a workspace that can run code, reach the internet and install packages. The scripts expect Linux or macOS with a `bash` shell, plus:

- Node.js and Python 3
- ffmpeg
- Chrome or Chromium

`scripts/setup.sh` installs the npm and Python libraries into `~/.pocketmmd` and your Python environment, and tells you if ffmpeg or Chrome is missing. Set `POCKETMMD_HOME` to use another folder.

## Limits

- PC edition: the scene and render pipeline are tested in Blender 5.1. The MMD Tools import (model, motion, physics) is still waiting for its first run with a real model.
- Tested with Claude only. ChatGPT, Gemini and other workspaces should work if they meet the requirements, but haven't been tried yet; some block internet access or browsers.
- Tested on one model so far. Others may need material fixes in `config.json`.
- PMX models only, not PMD.
- Camera `.vmd` files can't be loaded yet.
- Rendering takes about 2 seconds per frame on 2 CPU cores, or roughly 20 minutes for a 20-second video. Longer videos take proportionally longer; 16:9 takes about as long as 9:16, square a little less.
- Ratios other than 9:16 haven't been through a full test render yet.
- It doesn't create dances. An existing motion is required.

## Rights and credits

No models, motions or songs are included. Follow each creator's readme, credit them, and check their terms before any commercial use. The license below covers PocketMMD's own code, not the files you use with it.

PocketMMD is an unofficial fan-made tool. It isn't affiliated with MikuMikuDance or Anthropic.

It relies on [three.js](https://threejs.org) 0.160.0 (MMDLoader, IK and ammo.js physics), Puppeteer, node-unrar-js, NumPy, SciPy, librosa, soundfile, Pillow and ffmpeg. These are installed separately under their own licenses.

## License

[MIT](LICENSE)
