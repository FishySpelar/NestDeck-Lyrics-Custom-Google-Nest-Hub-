# NestDeck Lyrics

## Have you ever thought "Wow, I really don't do anything with my Nest Hub"
Well you're in luck
With the help of tools like NestDeck you can make it possible!
First off i'm going to tell you how to install Nest Deck because i'm not a horrible person, so I won't be gatekeeping this.
Head on over to https://nestdeck.base64.pt/ and press the huge Download button. For all my paranoid people don't worry it's not a virus.
From on there you can follow a YouTube tutorial, or figure it out yourself (which is reqlly easy for all my techy people)
Anyway the rest of the tutorial is in here. You're welcome


Live lyrics from Spotify on a Google Nest Hub, inside a [NestDeck](https://nestdeck.base64.pt/) webview.

- Line-synced lyrics with an estimated karaoke sweep
- Album cover background, progress bar and song time
- Clock and date when nothing is playing
- Optional dark deck theme (`theme.css`)

## What you need

- A Nest Hub already working with NestDeck
- A Windows PC that stays on while you use it
- Spotify Premium
- Python 3 (tick **Add to PATH** when installing)
- A free [Tailscale](https://tailscale.com/) account

## 1. Create a Spotify app

1. Open the [developer dashboard](https://developer.spotify.com/dashboard) and click **Create app**.
2. Choose any name and description.
3. Add this Redirect URI exactly: `http://127.0.0.1:5000/callback`
4. Select **Web API**, save, and copy the **Client ID**. You don't need the secret.

Everyone should make their own app and use their own Client ID.

## 2. Run the executable

Download this project, open its folder, type `cmd` in the address bar and run:

```
start nestlyrics.exe
```

Paste your Client ID and approve the sign-in in your browser. Leave the window open.

## 3. Give it a fixed https address

Install Tailscale, sign in, then run in a second Command Prompt:

```
tailscale funnel --bg 5000
```

If it asks you to enable Funnel, open the link it shows and run the command again. Copy your `https://....ts.net` address.

## 4. Add it to NestDeck

Open `nestlyrics-link.txt`, add its ending to your address, and put the result in a webview:

```
https://your-pc.your-tailnet.ts.net/your-secret-code/
```

## 5. Start with Windows

1. Press **Win+R**, type `shell:startup` and press Enter.
2. Right-drag `nestlyrics.exe` into that folder and choose **Create shortcuts here**.
3. Stop the copy in your Command Prompt, then restart your PC.

It now runs hidden when you log in. Tailscale must start with Windows too.

## Optional: deck theme

Paste the contents of `theme.css` into your deck's CSS box in the NestDeck editor.

## Privacy and safety

- Tailscale Funnel is **public**. Anyone with your full link can see what you're playing.
- Never share or upload `nestlyrics.json` (your sign-in) or `nestlyrics-link.txt` (your secret link). Blur the link in screenshots.
- To turn off public access: `tailscale funnel reset`

## Disclaimers
- You have to login via Spotify again about every 6 months or so.
- The Tailscale Funnel key also expires, by default about every 180 days. To disable this head over to https://console.tailscale.com/admin/machines and press "Disable Key Expiry" on your machine.

## Troubleshooting

| Problem | Try this |
| --- | --- |
| Blank or error in the webview | Check that the script is running and the link ends with your code and `/` |
| "No synced lyrics" | [LRCLIB](https://lrclib.net) may not have synced lyrics for that song |
| Sweep is early or late | It's estimated from line timings, not word timings |
| "Signed out" | End **Python** in Task Manager, then run `python nestlyrics.pyw` again |
| Changes don't show | End **Python** in Task Manager, start the script and reload the deck |
| Delayed? | Well unfortunately that's not a problem I know how to fix. Also it isn't that bad waiting 2 seconds when you take this whole project into account |

## Cool Stuff
- This repo is licensed under the MIT license, like the GitHub manual says, you can't go wrong with the MIT license.
- I was thinking of making a no reverse engineering license but I like open source, so I went with an open source license. I'm not powertripping
- If you do somehow reverse engineer the .exe file, a link back to the repo would be appreciated. 


## Credits

Built by @mr.rotmos on Discord or @FishySpelar on Github with help from Claude, an AI model by Anthropic. Lyrics come from LRCLIB. This is an unofficial project, not affiliated with Spotify, Google or NestDeck.
