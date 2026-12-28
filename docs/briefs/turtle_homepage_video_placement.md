# Turtle AI homepage video

Help new visitors understand Turtle AI by watching the 2-minute, 20-second introduction on the [documentation homepage](https://turtle-ai-docs.fly.dev/). Keep search easy to reach for returning readers.

## In scope

- Use the creator’s confirmed [Introducing Turtle AI video](https://youtu.be/3rYF_gZH8mE) for both the player and the direct YouTube link. YouTube returned embed details for this video.
- Keep the written introduction, the “Inside one plan step” card and the documentation search available without watching.

## Proposed placement

Place **Watch intro (2:20)** beside **Get started**. Keep the player below the introduction and above search. Load YouTube only on request and offer a direct link if playback fails.

- **Option A (recommended)** shows the branded thumbnail immediately. The button takes visitors to the video. This makes the introduction easy to spot.
- **Option B** keeps the player collapsed until visitors select **Watch intro**. This keeps search closer to the top of the page.

The live site currently blocks embedded players. Inline playback requires allowing the YouTube privacy-enhanced player in the [site configuration](../../website/nginx.conf). Verify playback, keyboard access and search on desktop and mobile before release.

## Open questions

- Should the homepage show the thumbnail immediately or keep the player collapsed? Both layouts can be mocked up before choosing.
