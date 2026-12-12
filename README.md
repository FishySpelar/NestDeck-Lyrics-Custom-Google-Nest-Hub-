# NestDeck-Lyrics-Custom-Google-Nest-Hub-
Have you ever thought "Wow, My Google Nest Hub is totally useless for me"
Well you're in luck, with me and Claude's detailed tutorial on how to change that!

(there is a copy of the following tutorial in the nestdeck-lyrics folder)


# NestDeck Lyrics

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

## 2. Run the script

Download this project, open its folder, type `cmd` in the address bar and run:

```
pip install requests
python nestlyrics.pyw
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
2. Right-drag `nestlyrics.pyw` into that folder and choose **Create shortcuts here**.
3. Stop the copy in your Command Prompt, then restart your PC.

It now runs hidden when you log in. Tailscale must start with Windows too.

## Optional: deck theme

Paste the contents of `theme.css` into your deck's CSS box in the NestDeck editor.

## Privacy and safety

- Tailscale Funnel is **public**. Anyone with your full link can see what you're playing.
- Never share or upload `nestlyrics.json` (your sign-in) or `nestlyrics-link.txt` (your secret link). Blur the link in screenshots.
- To turn off public access: `tailscale funnel reset`

## Troubleshooting

| Problem | Try this |
| --- | --- |
| Blank or error in the webview | Check that the script is running and the link ends with your code and `/` |
| "No synced lyrics" | [LRCLIB](https://lrclib.net) may not have synced lyrics for that song |
| Sweep is early or late | It's estimated from line timings, not word timings |
| "Signed out" | End **Python** in Task Manager, then run `python nestlyrics.pyw` again |
| Changes don't show | End **Python** in Task Manager, start the script and reload the deck |

## Credits

Built with help from Claude, an AI model by Anthropic. Lyrics come from LRCLIB. This is an unofficial project, not affiliated with Spotify, Google or NestDeck.
