# Children's Story Studio

English · [繁體中文](README.md)

An open toolkit for developing a child's story idea into a complete story, then producing a Traditional Chinese picture book with Zhuyin and a narrated video. This repository contains **generic code, workflow guidance, and a blank project template only**. It does not include anyone's finished story, illustrations, audio, or video.

## What it does

1. Use the [story workflow skill](.agents/skills/story-workflow/SKILL.md) to develop the draft from a children's writer's perspective and review it as a 5–7-year-old listener.
2. Use `init` to create a blank 24-page book project. Add your own images and short text, then build separate interior, front-cover, and back-cover PDFs with the bundled Zhuyin font.
3. Supply your own narration recordings to assemble an MP4 video and SRT subtitles.

The local layout script **does not call image or voice generation services by itself**; an agent with the relevant tools can help make those assets. The font places Zhuyin beside Chinese characters, but polyphonic readings and tone changes still need manual review. Video captions have one cue per scene; refine their timing before publication.

## Use it with an AI agent

Download the repository and open this folder as the agent's workspace. Agents that read `AGENTS.md` (such as Codex) can follow its pointer to `.agents/skills/story-workflow/SKILL.md`. For other agents, give this instruction explicitly:

> First read `AGENTS.md`, `.agents/skills/story-workflow/SKILL.md`, and `README.en.md`. Help me develop a child's story idea into a complete story for ages 5–7, then plan a 24-page picture book and narrated video. Preserve the child's core plot and author credit. Use `story_studio.py` to create my project. Keep my story, images, and audio under `projects/`; do not add them to the toolkit repository.

Then provide the child's story idea. The agent can help write, plan pages, review Zhuyin, and run the local scripts. Whether it can **make illustrations or synthesize speech directly** depends on its tools and service access. With image tools, ask it to establish a consistent character design and style, produce cover, interior, and back-cover illustrations, inspect text-safe areas, and save the art in `images/`. Without image tools, it should provide a page-by-page storyboard and art prompts, then continue once images are supplied. Confirm data transfer, cost, and licenses for any online image or voice service.

## Install

Use Python 3.10 or newer. Download and extract the repository from GitHub with **Code → Download ZIP**, or use `git clone`. Open a terminal in the extracted folder.

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**macOS / Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

In the following commands, `python` means the environment where you installed the packages. Use `.\.venv\Scripts\python.exe` on Windows or `.venv/bin/python` on macOS/Linux if needed.

## Start your own project

```sh
python story_studio.py init projects/my-story
```

This creates `projects/my-story/project.json` plus `images/` and `audio/`. The `projects/` directory is Git-ignored so your work is not uploaded by accident. Fill in the title, author, cover and back cover, and each page's image and short text. The template starts with 24 pages; you can use any **multiple of eight**. Set `text_position` to `top` or `bottom` for each page. Prepare your own artwork without baked-in Chinese text or Zhuyin.

The required field shape is shown below. This is a schema example, not a finished story:

```json
{
  "title": "Book title",
  "author": "Author",
  "trim_mm": [150, 200],
  "bleed_mm": 3,
  "front_cover": {"image": "images/cover.png", "text": ["Book title"], "text_position": "top"},
  "back_cover": {"image": "images/back_cover.png", "text": ["Back-cover synopsis"], "text_position": "top"},
  "pages": [
    {"image": "images/page_01.png", "text": ["A short page line."], "text_position": "bottom"}
  ],
  "video_scenes": [
    {"image": "images/cover.png", "audio": "audio/scene_00.mp3", "text": "Words spoken in this recording."}
  ]
}
```

Only one page is shown above. Your actual `pages` array must contain a multiple of eight pages. Video scenes can have any count. Each scene's `text` becomes its subtitle and should match its recording. Paths are relative to `project.json` and must stay inside that project folder.

## Build the book

```sh
python story_studio.py check projects/my-story/project.json
python story_studio.py book projects/my-story/project.json
```

The output is `projects/my-story/build/pdf/interior.pdf`, `front_cover.pdf`, and `back_cover.pdf`. Interior pages must be a multiple of eight; covers are separate. The default trim is 150 × 200 mm with 3 mm bleed on every edge, configurable in JSON. PDFs contain TrimBox and BleedBox. Confirm page size, binding, color, and cover requirements with your printer, and inspect every page for Zhuyin accuracy, legibility, and trim safety.

## Build a narrated video

Fill `video_scenes` with each image, MP3 recording, and the words actually spoken. You can record your own voice or use a voice service whose terms permit your intended use. For Mandarin narration, audition natural Taiwan Mandarin voices first. Then run:

An agent can first adapt the story into conversational narration, split it into scenes, and help audition several Taiwan Mandarin voices. The provider is not limited to ElevenLabs; choose according to voice quality, output rights, cost, and your preference. Save approved clips in order as `audio/scene_00.mp3`, `scene_01.mp3`, and so on. An agent with service access and your authorization to transmit the story text can help perform these steps; otherwise it should give you the exact scene scripts and clear instructions. If you choose ElevenLabs, see its [Text to Speech guide](https://elevenlabs.io/docs/eleven-creative/playground/text-to-speech) and [download instructions](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-do-i-download-generated-files-from-text-to-speech).

```sh
python story_studio.py video projects/my-story/project.json
```

The output is `projects/my-story/build/video/story.mp4` and `story.srt`. Each recording currently yields one subtitle cue. Listen through and refine the timing before uploading. Follow the voice provider's terms and confirm rights to your story, artwork, and sound.

## Web bookshelf and games

Reinstall requirements after updating. See the [website skill](.agents/skills/story-website/SKILL.md) and [minigame skill](.agents/skills/story-minigames/SKILL.md) for reader QA, touch controls and story-specific gameplay.

```sh
python story_studio.py web projects/my-story/project.json --title "My bookshelf" --out projects/build/site
```

Pass additional project JSON paths before the options for multiple books. Use a new or empty output directory. Open its index.html to test the cover shelf, page turns, spreads and zoom. The exporter renders trimmed WebP pages from the book PDFs. For a continuous spread, split a landscape master at the trim line, then add bleed to each half.

Optional top-level project settings for **eight interior pages**:

```json
{"web":{"audio":"audio/story.mp3","starts":[0,4,9,14,18,23,29,35,40,46],
        "find":[{"page":2,"name":"小花","x":35,"y":62}]}}
```

Use a complete MP3 with strictly increasing page starts in seconds including both covers, starting at zero (26 entries for 24 interior pages). Omit both audio fields for silent reading. Each optional find target uses the page number (front cover 0, first interior 1) and center percentages from the trimmed page's top left. The first target doubles as a demo. Other game types require custom development. Check rights and privacy before uploading only the exported contents, including font notices, to a static host. The exporter never uploads files.

Each item in `web.find` accepts an optional `"voice": "audio/hint-01.mp3"` inside the project. The clip loads on that target and replays on the first miss. A second miss or eight seconds reveals a hint. Players can mute prompts. Only selected clips are exported. The website needs no API key.

## License

The generic code and documentation in this repository use the [MIT License](LICENSE). The bundled font has separate terms listed in [Third-party notices](THIRD_PARTY_NOTICES.md). This toolkit does not change ownership of stories, images, or audio that you create with it.
