# Design audit for the Turtle AI homepage video

## Objective and audience

Help first-time visitors see how Turtle AI works by watching the 2-minute, 20-second introduction. The approved requirements place the branded thumbnail below the homepage introduction and above documentation search. Returning readers still need easy access to search. [Approved requirements](../../briefs/turtle_homepage_video_brief.md)

## Evidence inspected

- Visually inspected the live v2.7.0 homepage in Chromium at 1440 × 900 and 390 × 844 on December 27, 2026. Measured the introduction and search positions and confirmed that Ctrl+K focused the search field at the narrow viewport. [Live documentation homepage](https://turtle-ai-docs.fly.dev/)
- Reviewed the homepage markup, layout styles, navigation focus behavior, and approved visual system. [Homepage template](../../../website/templates/home.html) · [Styles](../../../website/static/styles.css) · [Navigation](../../../website/static/navigation.js) · [Approved website design](../turtle_documentation_landing_page/approved-design.md)
- Visually inspected the original branded thumbnail. It has high-contrast cream and lime copy on the left, with the turtle illustration on the right. The original is available among the local image generation outputs.

## Current design inventory

The desktop homepage places the introductory copy and actions to the left of the **Inside one plan step** card. The persistent green sidebar anchors navigation. The phone layout replaces the sidebar with a **Menu** button and stacks the copy, actions, and workflow card. At both widths, a bordered search panel follows the introduction and precedes **Find your path**. The live introduction has no video action or player.

## Strengths to preserve

- **Get started** leads the introduction, with quieter links for workflow guidance.
- The workflow card makes the engineer checkpoint easy to find through the lime highlight.
- Search has a visible title, a clearly outlined input, suggested destinations, and a keyboard shortcut that brings it into view.

## Findings by impact

| Impact | Observed evidence and likely effect | Design response |
| --- | --- | --- |
| High | The desktop search panel currently begins at about 740 px from the page top, within the first 900 px. At 390 px wide, it begins around 1,323 px, already below the first screen. A full-content-width 16:9 poster would add about 457 px on desktop and 197 px on the phone before section spacing and controls. | Show the search panel in the mockup so the additional scroll is visible. Use a compact heading and player controls. Preserve the search shortcut and its visible focus state. |
| High | The phone introduction fills the first screen and the workflow card continues below it. Without a shortcut, the thumbnail would sit well below the introductory actions. | Place **Watch intro (2:20)** near **Get started** as a secondary action. It should bring visitors to the video section. Keep Play as a distinct action within that section. |
| Medium | The thumbnail's large headline and turtle already occupy most of the image. A large overlay can obscure either focal point. | Keep the play treatment compact and check that its contrast, focus outline, and tap area work without covering the headline. |
| Medium | The live site has no inline playback path and its policy currently blocks external frames. Visitors may also encounter browser or network blocking after playback is added. | Show a persistent **Watch on YouTube** fallback and represent the poster and playing states in the mockup. [Site response headers](../../../website/nginx.conf) |

## Components, tokens, and assets to reuse

Use the current wordmark, paper background, dark green primary action, muted green text, mint workflow surface, subtle borders, and blue keyboard focus indicator. Reuse the typography, comfortable link target sizes, content measure, and phone gutters. Use the approved branded thumbnail at its native wide aspect ratio.

## Responsive and accessibility considerations

Check both sampled widths and one narrower phone width. Keep the title and fallback link readable outside the artwork. Make the jump link and Play control keyboard-accessible and show where focus goes after activation. Account for player controls when determining the narrow layout. [YouTube player sizing guidance](https://developers.google.com/youtube/player_parameters)

## Constraints and missing evidence

Playback, captions, focus inside the player, and blocked-player behavior still need validation with a working embed. The measured search positions describe the live baseline. The projected scroll increase uses the measured content widths and excludes new section spacing. The artwork is available for the mockup, though the homepage does not yet serve it.

## Prioritized mockup opportunities

1. Show one integrated direction using the selected visible-thumbnail treatment and compare desktop and phone views side by side.
2. Demonstrate the **Watch intro** jump, keyboard focus, and the placement of Play and **Watch on YouTube**.
3. Show the beginning of search and **Find your path** below the video to make the scroll tradeoff concrete.

## Proposed sections in page order

1. **Homepage introduction and workflow card** — show the new shortcut among the existing actions.
2. **Introduction video** — show the branded thumbnail, Play, and the YouTube fallback.
3. **Documentation search and getting-started transition** — provide enough context to judge search access and spacing below the video.
