# Turtle AI homepage introduction video

## Inline introduction

[Editable mockup](mockups/index.html) · [Desktop preview](mockups/previews/desktop.jpg) · [Phone preview](mockups/previews/phone.jpg) · [Simulated player on phone](mockups/previews/phone_player.jpg)

This direction follows the visible-thumbnail placement in the [approved requirements](../../briefs/turtle_homepage_video_brief.md). Let the homepage explain what Turtle AI is before asking visitors to watch. Keep **Get started** visually primary and give new visitors a direct path to the 2:20 introduction.

## Page structure and components

| Order | Existing design to retain | Proposed change |
| --- | --- | --- |
| 1. Homepage introduction | Green sidebar or phone Menu, introductory headline and copy, **Get started**, workflow links, and the **Inside one plan step** card with its lime checkpoint highlight. | Add the secondary **Watch intro (2:20)** link beside **Get started**. Wrap it to the next line when space is tight. |
| 2. Video introduction | Existing system type, green buttons, mint surfaces, and light borders. | Add a compact **Watch the Turtle AI introduction** heading followed by the branded 16:9 poster. Put the **Play intro (2:20)** button and persistent **Watch on YouTube** link in the strip below the picture so both the headline and turtle stay clear. |
| 3. Search and getting started | The bordered documentation search panel and the **Find your path** section that follows it. | Place the video immediately before search. Keep the existing Ctrl/Cmd+K shortcut and the search field's visible focus. |

The mockup includes representative navigation and getting-started links for context. It demonstrates the search position and shortcut. Full results continue to come from the site's existing search index.

## Tokens and assets

Use the current system sans-serif and page palette. The paper, ink, muted text, action green, sidebar green, lime, mint, and border colors are `#fcfdf9`, `#142c26`, `#52665f`, `#12583e`, `#103f30`, `#c0ed66`, `#f0f5ed`, and `#dbe3dc`, respectively. Keep the site's 3 px blue focus indicator at `#387ad6`. Style the new video card with a 14 px radius, a light border, and a mint control strip. Use the original branded thumbnail as the source for a locally hosted 1280 × 720 JPEG. The editable mockup includes optimized copies of the thumbnail and existing site wordmark. [Thumbnail](mockups/assets/intro_thumbnail.jpg) · [Source wordmark](../../../assets/Turtleai_logo/png/turtle-ai-logo-with-slogan-1024w.png) · [Site stylesheet](../../../website/static/styles.css)

## Responsive layout and tradeoff

Use the full existing reading column for the poster. Maintain the 900 px outer reading width, the 44 px desktop and 20 px phone gutters, and the current intro and sidebar breakpoints. At 1440 px the poster is about 810 × 456 px. At 390 px it is about 348 × 196 px. At 320 px the title and controls wrap and the full poster stays in view. Keep the poster at 16:9 and allow the activated player region to grow to at least 200 px tall on narrow phones.

In this mockup, search begins about 1,338 px from the top at 1440 px wide and 1,660 px at 390 px wide. The audit measured about 740 px and 1,323 px on the live page. These values compare the mockup with the audit baseline, and include any differences in how the surrounding content wraps. Search falls below the first desktop screen in this direction. Its keyboard shortcut gives returning readers a way to reach the field directly. [Audit](audit.md)

## Interaction and accessibility

- **Initial state.** Show the poster and duration with a native Play button and a direct [Watch on YouTube](https://youtu.be/3rYF_gZH8mE) link. The image has descriptive alternative text. Use 44 px minimum control heights, visible keyboard focus, and text for the actions.
- **Jump to video.** The hero link scrolls to and focuses the video heading. The Play button is the next tab stop. Moving to the section leaves the poster visible until Play is activated.
- **Player state.** The mockup replaces the poster with a labeled, focusable player preview and moves focus there. **Back to thumbnail** is a mockup control for revisiting the initial state and returns focus to Play. The live experience should instead start the actual player on activation, name its frame, and validate that users can enter and leave its controls by keyboard. The YouTube link remains visible throughout.
- **Fallback.** Keep the direct YouTube link visible when the player is slow, unavailable, or blocked, and when JavaScript is disabled. The isolated mockup shows this persistent path and does not attempt to detect embed failures.

## Implementation implications

Integrate the heading and video card with the homepage before the existing search placement marker. Serve the poster as a mapped raster asset. Load the fixed privacy-enhanced YouTube player only after activation. Allow its frame origin in the site's policy and preserve `frame-ancestors 'none'`. Validate playback, captions, keyboard focus across the iframe, small-screen player controls, and the fallback on a served build. Keep documentation search working from its existing index and keyboard shortcut. [Homepage template](../../../website/templates/home.html) · [Site response headers](../../../website/nginx.conf) · [Feature plan](../../plans/turtle_homepage_video_plan.md) · [YouTube player guidance](https://developers.google.com/youtube/player_parameters)

## Preview verification

Rendered and visually inspected the full desktop (1440 × 900 viewport) and phone (390 × 844 viewport) layouts and the simulated player on the phone. Chromium checks at those widths and 320 × 720 confirmed the section order, no horizontal overflow, minimum target sizes, the jump and Play focus sequence, the persistent YouTube link, and Ctrl/Cmd+K focus. The phone Play control also responded to touch. With JavaScript disabled, the poster, fallback link, and navigation remained available. Opening the mockup and activating the simulated player made no external requests. Playback and documentation search results are outside the simulation.
