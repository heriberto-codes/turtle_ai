# Turtle AI homepage introduction video

status: approved
feature_slug: turtle_homepage_video
requirements_owner: turtle-clarify
approved_on: 2026-12-27
approval_note: The user explicitly approved the consolidated requirements after choosing the visible thumbnail below the homepage introduction.

## Goal and users

Help new visitors understand Turtle AI with the 2-minute, 20-second [introduction video](https://youtu.be/3rYF_gZH8mE). Keep documentation search easy to reach for returning readers.

## Scope

- Add the confirmed YouTube video to the documentation homepage.
- Show a branded thumbnail on page load directly below the homepage introduction and above documentation search.

## Exclusions

- Video editing, self-hosting and additions to other documentation pages.

## Behavior and ownership

- Place **Watch intro (2:20)** near **Get started** and link it to the video section.
- Display the existing Turtle AI thumbnail with an accessible play control. Activating that control loads the embedded YouTube player and starts playback.
- Serve the thumbnail from the documentation site so loading the page does not contact YouTube. Provide a direct **Watch on YouTube** link for visitors who cannot use the embedded player.

## Acceptance criteria

- On desktop and mobile, the branded thumbnail appears below the introduction and above search. **Watch intro (2:20)** takes visitors to the video section.
- Visitors can launch the player with a pointer, touch or keyboard. The homepage makes no YouTube requests before playback is requested.
- The correct video plays in the homepage player. The direct YouTube link works independently of the embedded player.
- Documentation search and its keyboard shortcut still work with the video visible.

## Constraints

- The visible thumbnail uses vertical space before search, especially on mobile. Fit the thumbnail and controls within the existing content area at supported screen widths.
- The current site policy blocks external frames. Inline playback needs a narrowly scoped permission for the YouTube player while preserving the site's protection against other sites framing its pages.

## Open questions

None.

## References

- [Placement notes](turtle_homepage_video_placement.md)
- [Approved documentation website design](../design/turtle_documentation_landing_page/approved-design.md)
- [Approved website browser security requirements](turtle_website_security_hardening_brief.md)
- [Homepage template](../../website/templates/home.html)
- [Website response headers](../../website/nginx.conf)
