# Add the Turtle AI introduction video to the documentation homepage

**Selected backlog item** — add the Turtle AI introduction video to the documentation homepage

**Feature slug** — `turtle_homepage_video`

## Architecture grounding

The Python builder renders `/` from authored HTML and mapped sources. It inserts the shared search pane at the homepage search marker, copies explicitly mapped raster assets, and bundles named scripts. Search reads a generated static index. Playback uses only page-local browser state. The website has no application server, database, or authentication. NGINX serves the checked static output, and the existing release workflow publishes eligible stable builds to Fly.io. [Architecture](../../architecture.md#documentation-preview-build) · [Repository map](../../repo_map.md#documentation-website)

## Approved requirements grounding

Show the locally hosted poster below the introduction and above search. Use **Watch intro (2:20)** to jump to the video. A pointer, touch, or keyboard activation of Play loads video `3rYF_gZH8mE` in the page. Keep the direct YouTube link and preserve documentation search. Opening the page or following the jump link makes no YouTube requests. [Approved video requirements](../briefs/turtle_homepage_video_brief.md)

The **Inline introduction** design specifies the full-width branded poster, controls below the artwork, and a secondary jump link beside **Get started**. The user accepted the extra scroll before search on desktop and phone. Preserve the existing site's shell, search, and protection against framing. [Approved video design](../design/turtle_homepage_video/approved-design.md) · [Design checkpoint](../design/turtle_homepage_video/checkpoint.md) · [Homepage design](../design/turtle_documentation_landing_page/approved-design.md) · [Website security requirements](../briefs/turtle_website_security_hardening_brief.md)

## Tech stack

Python 3.13 static builder, authored HTML/CSS/JavaScript, the YouTube iframe player, and NGINX in Docker. Validation uses unittest, Playwright Chromium, and the checked static container.

## Files impacted

- `assets/turtle_ai_youtube_thumbnail.jpg` and [website/content_map.json](../../website/content_map.json) admit the existing artwork as a local raster.
- [website/templates/home.html](../../website/templates/home.html), [website/static/styles.css](../../website/static/styles.css), [scripts/website/build.py](../../scripts/website/build.py), and `website/static/home_video.js` own the section, asset route, layout, and homepage player.
- [website/nginx.conf](../../website/nginx.conf) permits the selected player origin.
- [tests/website/test_build.py](../../tests/website/test_build.py) owns the fixture inputs and expected output manifest. [tests/website/test_browser.py](../../tests/website/test_browser.py) and [tests/website/test_container.py](../../tests/website/test_container.py) cover browser behavior and served headers.

## Data and database changes

None. The approved video ID and artwork are static inputs.

## API endpoints

Reuse the homepage and static asset routes. Playback uses the fixed external YouTube iframe URL. No application API endpoints are needed.

## Frontend components

Add **Watch intro (2:20)** beside the primary **Get started** action, targeting the focusable **Watch the Turtle AI introduction** heading. Place the video card after the complete intro and workflow card and before the shared search marker. Use the full reading width for the 16:9 poster, with descriptive alternative text. Put the **Play intro (2:20)** button and **Watch on YouTube** link in a mint strip below the artwork. Reuse the existing tokens, 3 px keyboard focus indicator, sidebar and intro breakpoints, 900 px outer reading width, and 44 px desktop and 20 px phone gutters. Use a 14 px card radius and let the controls wrap with 44 px minimum target heights. Keep the player region at least 200 × 200 px at supported narrow widths. [Approved visual and responsive requirements](../design/turtle_homepage_video/approved-design.md) · [YouTube player sizing](https://developers.google.com/youtube/player_parameters)

## Implementation approach

First build the poster, jump link, and direct link. Resolve the poster URL from the explicit asset map and reserve the new heading ID under the builder's landing anchor checks. Reuse the site's fragment navigation for scroll and focus.

Then register a local script on `/` and reveal the native Play button when its handler is ready. On activation, replace the poster with one named privacy-enhanced iframe, request playback with `autoplay=1`, and use `playsinline=1` for mobile. Keep focus in the video section and allow forward and reverse keyboard navigation through the player and fallback. The independent YouTube link remains available during loading, playback, or failure, and with JavaScript disabled. [YouTube embedding](https://support.google.com/youtube/answer/171780?hl=en) · [Player parameters](https://developers.google.com/youtube/player_parameters)

## Risks and edge cases

- The full-width poster puts search below the first desktop screen and adds scroll on mobile. Keep Ctrl/Cmd+K working and verify there is no horizontal overflow at 320 px.
- The 16:9 poster can be shorter than the player minimum on phones. Allow the activated region to grow vertically and verify the actual controls fit.
- Content blockers, browser autoplay rules, or YouTube restrictions can interrupt inline playback. Keep the direct link available and retain the player's own controls.

## Security concerns

The current policy blocks external frames via `default-src 'none'`. For the player step, add only `https://www.youtube-nocookie.com` to `frame-src`. Preserve `frame-ancestors 'none'`, `Referrer-Policy: strict-origin-when-cross-origin`, and the other existing directives. Use a fixed video URL and local script and artwork. Verify that page load and navigation to the video heading send no YouTube requests. [CSP frame-src](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-src) · [YouTube embedding and referrer requirements](https://support.google.com/youtube/answer/171780?hl=en)

## Testing strategy

- For the poster step, build and check a fresh preview. Verify the emitted JPEG, heading target, section order, direct link, and layout at 1440, 390, and 320 px. Exercise the jump and its focus, documentation search results, and Ctrl/Cmd+K. Confirm the poster and direct link remain available without JavaScript.
- For the player step, check that the script is loaded only on the homepage and Play is available only when wired. In Chromium, test pointer, touch, and keyboard activation, one named iframe with the fixed URL, focus continuity, responsive player sizing, retained search behavior, and a persistent direct link when frame requests are blocked. Capture requests before activation to verify no YouTube traffic on load or jump. Extend the existing build fixture inputs and expected output as new assets and scripts are introduced.
- Verify the served CSP and packaged output with the container regression. Check actual playback, captions, keyboard entry and exit across the iframe, and mobile controls against the served preview. An intercepted embed covers the homepage behavior. Actual YouTube playback requires a served browser check.

## Assumptions and unresolved questions

Use the reviewed 1280 × 720 JPEG as the source for a dedicated production asset. The builder reads it from the public asset map. No architecture or requirements conflicts surfaced in planning. YouTube returned embed metadata for the confirmed video during requirements work. Playback, caption availability, and keyboard behavior in the actual embed remain to be verified. [Reviewed thumbnail](../design/turtle_homepage_video/mockups/assets/intro_thumbnail.jpg)

## Step-by-step plan

- [x] Build the approved video section with the branded poster and a persistent **Watch on YouTube** link below it. Add the **Watch intro (2:20)** jump beside **Get started**, target the video heading, and place the card between the full introduction and search. Use `assets/turtle_ai_youtube_thumbnail.jpg`, `website/content_map.json`, `website/templates/home.html`, `website/static/styles.css`, and `scripts/website/build.py` to resolve the mapped poster and reserve the landing anchor.
- [x] Enable **Play intro (2:20)** in the control strip and insert the named privacy-enhanced iframe only on activation. Keep focus in the video section, preserve the fallback link, and fit the player on phones. Use `website/static/home_video.js`, `website/templates/home.html`, `website/static/styles.css`, and `scripts/website/build.py` for homepage-only playback. Add the fixed frame origin in `website/nginx.conf` while preserving the existing referrer and framing protections.
