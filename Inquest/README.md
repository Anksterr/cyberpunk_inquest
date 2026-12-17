# INQUEST × WDCT

[Open the local site](http://127.0.0.1:4176/) · [Event](http://127.0.0.1:4176/#/) · [Club](http://127.0.0.1:4176/#/club) · [About](http://127.0.0.1:4176/#/about) · [Leaderboard](http://127.0.0.1:4176/leaderboard/)

The WDCT site and the INQUEST treasure hunt share navigation, typography, sound controls and a black and acid-green palette. The event opens first. Use **Club** and **About** to explore the team and its studio sessions. Bookmarks to the former project gallery open the event page.

## Run the local preview

This folder contains the complete INQUEST frontend and a local Django preview. The preview uses sample players and simulated sign-in. Use fictional details in the forms. The club's original backend and database are separate.

1. Extract `Inquest.zip` and open the `Inquest` folder. The launcher uses Node.js 18 or later and Python 3.10 or later.
2. On Windows, double-click **Start preview.cmd**. On macOS or Linux, run `node serve.mjs` from this folder. The first run needs an internet connection to install the Python dependencies into `.preview-venv`.
3. When the terminal prints the preview address, open [INQUEST](http://127.0.0.1:4176/) in a browser. Leave the terminal open while using the site. Press **Ctrl+C** to stop the local server.

To run with Python alone, open PowerShell in the extracted `Inquest` folder and run these commands. If the Python launcher is unavailable, replace `py -3` with the path to your Python executable.

```powershell
py -3 -m venv .preview-venv
.\.preview-venv\Scripts\python.exe -m pip install -r preview-requirements.txt
.\.preview-venv\Scripts\python.exe -B preview.py
```

## Explore the site

Move the pointer over the large INQUEST logo on the entrance screen to move the green scan and glitch across the letters. Tap the logo on a phone for a short preview. Move along the particle ring to send a ripple around its rim. The event and club backgrounds respond to pointer movement, scrolling and the soundtrack. Forms and rankings use a quieter version of the same effect. The entrance buttons work independently of this effect.

- Navigate between Event, Club, About, Leaderboard, Contact, [Log In](http://127.0.0.1:4176/signin/) and [Sign Up](http://127.0.0.1:4176/signup/). The particles and soundtrack continue through the transitions. On the account pages, watch the characters fall across the hood and drift off the shoulder. With reduced motion enabled, the portrait stays still.
- **Enter with sound** starts the synthesized soundtrack with a chime. **Enter without sound** starts muted. The right-edge control remembers the choice in the current tab. Choose **Play sound** to turn it on, **Resume sound** if the browser paused playback, or **Sound on** to mute. Audio pauses while the page is hidden or an audio clue plays.
- Browsers without a working Web Audio engine use a 49-second stereo recording of the same score. The recording loops without the interactive cues. [Play the recording directly](http://127.0.0.1:4176/static/club/inquest-score.mp3) to check your browser's audio output.
- On the event or club page, move the pointer over the type. Press and hold the background or Space for about 1.6 seconds, then release. The site respects the system setting for reduced motion.
- Select **How to play** for the rules or **Enter hunt** to try three sample levels as Mira Sen. Try a hint, submit an answer and check the profile and leaderboard.
- Compare the [upcoming](http://127.0.0.1:4176/#/), [live](http://127.0.0.1:4176/?phase=live#/) and [ended](http://127.0.0.1:4176/?phase=ended#/) views. The preview sets the start time to 3 days, 9 hours and 41 minutes after the server starts.

<details>
<summary>Practice answers</summary>

1. echo
2. mirror
3. moon

</details>

## Edit the frontend

| Area | Files |
| --- | --- |
| Event entrance, countdown and actions | [welcome.html](inqapp/templates/welcome.html), [timer.html](inqapp/templates/timer.html), [event-stage.html](inqapp/templates/event-stage.html) |
| Shared navigation and sound control | [shell.html](inqapp/templates/shell.html), [frame-nav.html](inqapp/templates/frame-nav.html), [frame-footer.html](inqapp/templates/frame-footer.html) |
| Club copy, inbox and headline positions | [club.js](inqapp/static/club/club.js) |
| Page transitions | [routes.js](inqapp/static/club/routes.js), [routes.css](inqapp/static/club/routes.css), [main.js](inqapp/static/club/main.js), [pages.js](inqapp/static/club/pages.js) |
| Animated code portrait | [operative.js](inqapp/static/club/operative.js), [character shading](inqapp/static/club/operative.bin), [portrait.js](inqapp/static/club/portrait.js) |
| Particle ring, shared field and lens | [portal.js](inqapp/static/club/portal.js), [scene.js](inqapp/static/club/scene.js), [ambient.js](inqapp/static/club/ambient.js), [shaders.js](inqapp/static/club/shaders.js) |
| Synthesized audio and controls | [audio.js](inqapp/static/club/audio.js), [frame.js](inqapp/static/club/frame.js), [fallback music](inqapp/static/club/inquest-score.mp3) |
| Layout, event styling and account pages | [club styles](inqapp/static/club/), [event assets](inqapp/static/matrix/), [templates](inqapp/templates/) |

Check the [2025 organizer details](inqapp/templates/contact.html) before the next event. The club inbox is blank. Set `club.email` to enable addressed email drafts. Visitors can already reach the event heads through **Contact**. The club pages include sample studio descriptions. The local preview has no mailing list or email delivery.

## Use the frontend with the supplied Django project

The archive includes the redesigned frontend and a standalone preview runner. The original project, database, authentication code and event logic are unchanged.

1. Make a working copy of the original project. From this folder, merge **only** `inqapp/templates/`, `inqapp/static/` and `templates/registration/` into their matching directories beside `manage.py`. Replace matching files and retain any other existing files.
2. Keep the original backend dependencies and settings. Keep `preview.py`, its requirements and the launchers separate. The preview uses Django 5.2, sample players, simulated sign-in and temporary progress. Use fictional information in its forms. Restarting the preview clears demo sessions.
3. Supply the actual event dates and challenge data through the existing views. The templates read `started`, `starttime`, `timeleft`, `message` and the signed-in user. They keep Django URL names, form posts and CSRF fields. With the preview flag absent, the upcoming event offers registration or a profile, the live event offers sign-in or entry, and the ended event links to the leaderboard.
4. Before accepting real accounts, remove password logging in the original `inqapp/forms.py` line 14 and `inqapp/views.py` line 200. Check guest access to questions and completion of the final level against the actual backend. The original push notification prompt is omitted.

The interactive club design draws on [NICE Underground](https://niceunderground.xyz/). The scene, code, sound and artwork run locally. See [artwork notes](ARTWORK.md) for event assets.

## Type credits

- [Nohemi](https://rajputrajesh-448.gumroad.com/l/NOHEMI9) by Rajesh Rajput, Medium and SemiBold. The supplied web fonts are unmodified. [Typeface terms](https://myfontlib.com/fontswebsite/file/sans-serif/202304/nohemi-typeface_45/EULA.pdf).
- [IBM Plex Mono](https://github.com/IBM/plex) by IBM. [SIL Open Font License](inqapp/static/club/fonts/PlexMono-OFL.txt).
- [Inter](https://rsms.me/inter/) by Rasmus Andersson and contributors. [SIL Open Font License](inqapp/static/club/fonts/Inter-OFL.txt).
- The event uses Chakra Petch, IBM Plex Mono and Space Grotesk. Their [licenses](inqapp/static/matrix/fonts/) accompany the font files.
