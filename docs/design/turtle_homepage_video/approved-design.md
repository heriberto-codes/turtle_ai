---
feature_slug: turtle_homepage_video
status: approved
approved_on: 2026-12-27
selected_direction: Inline introduction
---

# Approved design — Inline introduction

The user explicitly approved **Inline introduction** for `turtle-plan` on December 27, 2026. Approval authorizes planning only. [Checkpoint record](checkpoint.md)

## Goals and page order

Help new visitors understand Turtle AI through the 2:20 introduction and keep documentation search reachable by keyboard. [Approved requirements](../../briefs/turtle_homepage_video_brief.md)

1. Keep the homepage introduction and **Inside one plan step** card first. Add **Watch intro (2:20)** beside the primary **Get started** action. The jump link focuses the video heading.
2. Show **Watch the Turtle AI introduction** and the full-width branded 16:9 poster. Place **Play intro (2:20)** and the persistent **Watch on YouTube** link below the artwork. Start the privacy-enhanced player for the [confirmed video](https://youtu.be/3rYF_gZH8mE) on activation. Serve the poster locally and keep the direct link available when inline playback is unavailable.
3. Keep documentation search and **Find your path** after the video. Preserve search and Ctrl/Cmd+K focus access.

## Visual and responsive requirements

- Reuse the existing Turtle AI wordmark, system sans-serif, paper `#fcfdf9`, ink `#142c26`, muted text `#52665f`, action green `#12583e`, rail `#103f30`, lime `#c0ed66`, mint `#f0f5ed`, border `#dbe3dc`, and 3 px focus indicator `#387ad6`. Use the branded thumbnail and a 14 px card radius with a light border and mint control strip. [Thumbnail reference](mockups/assets/intro_thumbnail.jpg)
- Preserve the 900 px outer reading width, 44 px desktop and 20 px phone gutters, and existing sidebar and intro breakpoints. Let links and controls wrap without horizontal overflow. Keep 44 px minimum control heights and allow the activated player region at least 200 px of height on narrow phones.
- Use a descriptive poster alternative and a named player. Verify keyboard entry and exit, and keep the fallback link visible in both poster and player states.

## Accepted tradeoff and remaining validation

The user accepted that the poster moves search below the first desktop screen and farther down on phones. The preview demonstrates the layout and keyboard path. Live playback, captions, keyboard behavior inside the frame, narrow-screen controls, and fallback behavior still require validation on a served build. The plan must account for the required player origin in the site policy and preserve `frame-ancestors 'none'`.

[Audit](audit.md) · [Design specification](design-spec.md) · [Selected mockup](mockups/index.html)
