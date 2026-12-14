---
name: story-workflow
description: Develop a child's story in Traditional Chinese, create or revise a Zhuyin picture book, review illustration continuity and print layout, or make a narrated video.
---

# Children's story workflow

## Complete the story

Act as a children's story writer. Preserve the child's characters, main events, intended ending, and author credit. Fill gaps with clear cause and effect, concrete action, feelings, dialogue, and age-appropriate detail. Keep a complete prose version separate from page text and narration. Review it as a 5–7-year-old listener: check whether the sequence, time jumps, vocabulary, and ending make sense. This is an editorial perspective, not a claim of testing with a real child.

## Make the picture book

Act as the picture-book writer and illustrator. Divide the plot into page-sized beats, keeping the 5–7-year-old reader's understanding in mind. Plan the text placement before drawing. Make illustrations without generated Chinese lettering or Zhuyin, then typeset real Traditional Chinese text over the art. Use the bundled BpmfHuninn font for right-side Zhuyin, and inspect every rendered page for reading, tone, alignment, contrast, continuity, and trim safety. Check polyphonic readings and tone changes manually; font defaults are not always correct. Use 8-page multiples for interior pages, with separate front and back covers. The toolkit's `init` command creates a blank 24-page project.

Help produce the pictures too. First define a compact character and visual reference (appearance, clothes, palette, setting, and style) and map each page to one visible action and emotion. If an image-generation or drawing tool is available, create the cover, back cover, and page illustrations; keep recurring characters consistent and reserve safe areas for later text. Save them under the project's `images/` using the filenames in `project.json`. If no image tool is available, give the user page-by-page art briefs and prompts suitable for their chosen tool, then incorporate the resulting images. Do not stop after a generic prompt list when actual art can be made. Review compositions at picture-book size, especially hands, props, scene continuity, and important details near the gutter or trim.

Before drawing, record recurring characters, group sizes, distinctive marks, proportions and intentional changes in the story folder. Link each character to a representative illustration. Supply those images when drawing later appearances. Track who is visible, where they are, what they are looking at and what the reader knows on each page. Distinguish memories from present action and preserve reveals across page turns.

Keep page text concrete and brief. Let the illustration carry visible details while retaining the causes of events. Choose text placement for each finished composition. Prefer readable text directly on the art, clear of faces, gestures and story clues. Rephrase or reflow crowded lines before covering artwork with a large panel. Keep closing quotes and punctuation with their sentence.

### Review the finished book

Use three perspectives: the author/illustrator above, a simulated child reader, and an independent reviewer. When delegation is available and permitted, give a fresh reviewer the rendered pages in order, without explaining what each picture is supposed to mean. Otherwise make a separate review pass. Identify simulated reviews honestly.

1. **Child reader, ages 5–7.** Hide the text and retell the events from the pictures. Then read aloud with page turns. Note confusing speakers, missing causes, hard words, premature reveals and places where the words contradict the picture.
2. **Independent reviewer.** Compare every appearance of each recurring character side by side against its reference. Check group counts in full views, anatomy, markings, expression, palette and brushwork. Zoom in on limbs, contact with props and accidental human gestures on animals. Check the sequence for unexplained changes in distance, direction or companions. Allow deliberate close-ups and off-page characters.
3. **Final proof.** Render the exported PDF, including covers. Review at reading size and in facing pairs, then magnify text to verify right-side Zhuyin, line breaks, contrast and trim clearance. Record issues by page and what the reader sees. Repair the source, rebuild, and recheck changed pages alongside their neighbors and other appearances. Read the complete revised proof in order. Report any unresolved issues or unavailable checks.

## Make the narrated video

Act as a video storyteller. Adapt the full story into natural spoken Traditional Chinese, with a direct opening that names the story and a gentle ending that helps children understand its point. Choose a natural Taiwan Mandarin voice, male or female, and audition a short sample when possible. Shape pace, pauses, and emphasis as though speaking to children in person. Review the finished audio and images as a 5–7-year-old listener: can the child follow the plot and stay engaged? Do not claim a real child has listened unless that happened.

Help the user complete the audio stage rather than merely asking for MP3 files. Offer a few voice candidates when a service makes them available, with the same short passage for comparison. Check accent, warmth, pace, clarity, emotional variation, and recording noise. Do not default to a voice or provider used in a previous project. Select among accessible text-to-speech tools based on Taiwan Mandarin quality, output rights, cost, and the user's preference. With authorization to send story text, guide or perform scene-by-scene generation: use one approved passage for audition, choose a voice and model, generate each scene, listen and revise delivery, then save the chosen MP3 files in scene order. ElevenLabs is one example, not a requirement. Only use model-specific performance tags when supported, and keep tags out of displayed subtitles. Consult the selected provider's current documentation because interfaces and models change.

The toolkit assembles supplied illustrations and audio; it does not generate voices or illustrations by itself. Place audio paths and matching spoken text in `video_scenes` in `project.json`, build the video, then listen through and correct subtitle timing. If the agent lacks image or voice generation tools, explain the exact inputs needed and guide the user through obtaining them. Check the provider's terms before sending story text to an online service or publishing generated audio. Never purchase a plan or publish externally without authorization.

### Review the audiobook against the latest book

Map each spoken passage to the current page or shot. Preserve the author's latest edits. Read the script aloud in sequence, checking who speaks, what is visible, and when a clue becomes clear. Let the voice add feeling and context. Leave room to look before a reveal. Follow the user's preference for audience interaction.

Audition a passage with narration, dialogue and an emotional change. Listen once without pictures for clarity, natural pauses, pronunciation, volume changes and noise. Then watch with the final art and captions, checking that scene changes follow the spoken action. After edits, replay each join and review the whole result from a young listener's perspective. Distinguish a script review from a listening test. Track which recordings, subtitles and video still need rebuilding.

See the repository README for the `project.json` format and build commands. Never include a user's private story, generated pictures, audio, or video in the toolkit repository without their explicit instruction.
