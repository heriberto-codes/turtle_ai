# Turtle AI homepage introduction video

## Summary

- **Watch intro (2:20)** beside **Get started** jumps to the branded poster below the homepage introduction and above search. **Play intro (2:20)** starts inline playback, and **Watch on YouTube** provides an independent link. [Approved requirements](../briefs/turtle_homepage_video_brief.md) · [Completed plan](../plans/turtle_homepage_video_plan.md)

## Architecture Impact

- The static builder maps the approved JPEG and adds a deferred player script only to the homepage. The script creates one titled privacy-enhanced iframe on activation, restores focus to the section heading, and leaves the direct link available. [Asset map](../../website/content_map.json) · [Homepage builder](../../scripts/website/build.py) · [Player script](../../website/static/home_video.js)
- The served Content Security Policy permits frames from `https://www.youtube-nocookie.com`. It retains `frame-ancestors 'none'` and the `strict-origin-when-cross-origin` referrer policy. [NGINX configuration](../../website/nginx.conf)

## Decisions

- Serve the approved 1280 × 720 poster locally so opening the homepage or following the jump link sends no requests to YouTube. Keep the poster and direct link usable with JavaScript disabled. [Approved design](../design/turtle_homepage_video/approved-design.md) · [Poster](../../assets/turtle_ai_youtube_thumbnail.jpg)
- Wrap the controls on narrow screens and keep the player at least 200 px tall. The video includes its own captions. The duplicate automatic English subtitle track was removed in YouTube Studio. [Player styles](../../website/static/styles.css)

## Test Impact

- All 67 focused checks passed locally. The 36 build tests covered packaging and homepage-only script loading. The 31 Chromium and container tests covered activation by pointer, touch, and keyboard, layout at 320 px, search, fallback navigation, and response headers. [Build tests](../../tests/website/test_build.py) · [Browser tests](../../tests/website/test_browser.py) · [Container tests](../../tests/website/test_container.py)
- The maintainer confirmed the manual walkthrough on the local NGINX preview, including inline playback with captions built into the video. The broader publication suite requires Bash 4.4 or later and could not complete on the local system. [Completed plan](../plans/turtle_homepage_video_plan.md)

## Deployment Notes

- Validation covered the local preview. Production rollout is pending through the existing stable-release workflow. [Release publication workflow](../guides/website_maintenance.md#release-publication-workflow)

## Follow-ups / Accepted Risks

- The same 255 KiB poster loads on desktop and mobile. Visitors whose browser or content blocker prevents inline playback can use the direct YouTube link.
