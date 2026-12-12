"""Spotify lyrics page for a NestDeck webview. First run: python nestlyrics.pyw"""
import base64, hashlib, json, re, secrets, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse
import requests

PORT = 5000
REDIRECT = f"http://127.0.0.1:{PORT}/callback"
HERE = Path(__file__).resolve().parent
CFG = HERE / "nestlyrics.json"          # holds your sign-in: never share it
LINK = HERE / "nestlyrics-link.txt"
TOKEN_URL = "https://accounts.spotify.com/api/token"

cfg = json.loads(CFG.read_text()) if CFG.exists() else {}
lock = threading.Lock()
access, expires, cached, cached_at, wait_until = "", 0, None, 0, 0
lyrics, pending = {}, {}

def save():
    CFG.write_text(json.dumps(cfg))

def token(data):
    global access, expires
    r = requests.post(TOKEN_URL, data={**data, "client_id": cfg["client_id"]}, timeout=10)
    if r.status_code == 400 and "invalid_grant" in r.text:
        cfg.pop("refresh", None)
        save()
    r.raise_for_status()
    j = r.json()
    access, expires = j["access_token"], time.time() + j["expires_in"] - 60
    cfg["refresh"] = j.get("refresh_token", cfg.get("refresh"))
    save()

def find_lyrics(item):
    if item["id"] in lyrics:
        return lyrics[item["id"]]
    q = {"track_name": item["name"], "artist_name": item["artists"][0]["name"]}
    head = {"User-Agent": "nestlyrics/1.0"}
    length = item["duration_ms"] / 1000
    r = requests.get("https://lrclib.net/api/get", headers=head, timeout=10,
                     params={**q, "album_name": item["album"]["name"], "duration": round(length)})
    text = r.json().get("syncedLyrics") if r.ok else None
    if not text:
        # drop extras such as "(feat. X)", "[Remix]" or "- Remastered 2011"
        clean = re.sub(r"\s*[\(\[].*?[\)\]]|\s+-\s+.*$", "", item["name"]).strip() or item["name"]
        for name in dict.fromkeys([item["name"], clean]):
            r = requests.get("https://lrclib.net/api/search", headers=head, timeout=10,
                             params={**q, "track_name": name})
            r.raise_for_status()
            found = [x for x in r.json()
                     if x.get("syncedLyrics") and abs(x["duration"] - length) < 8]
            if found:
                text = min(found, key=lambda x: abs(x["duration"] - length))["syncedLyrics"]
                break
        text = text or ""
    lines = [[int(m) * 60 + float(s), words.strip()]
             for m, s, words in re.findall(r"\[(\d+):(\d+(?:\.\d+)?)\](.*)", text)]
    lyrics[item["id"]] = lines
    return lines

def now():
    global cached, cached_at, wait_until, expires
    with lock:
        if cached and time.time() - cached_at < 2.5:
            age = time.time() - cached_at if cached.get("playing") else 0
            return {**cached, "pos": cached.get("pos", 0) + age}
        if time.time() < wait_until:
            return {"msg": "Spotify is busy, waiting..."}
        if "refresh" not in cfg:
            return {"msg": "Signed out: run nestlyrics.pyw again on your PC"}
        if time.time() > expires:
            token({"grant_type": "refresh_token", "refresh_token": cfg["refresh"]})
        r = requests.get("https://api.spotify.com/v1/me/player/currently-playing",
                         headers={"Authorization": f"Bearer {access}"}, timeout=10)
        if r.status_code == 429:
            wait_until = time.time() + int(r.headers.get("Retry-After", 30))
            return {"msg": "Spotify is busy, waiting..."}
        if r.status_code == 401:
            expires = 0
        if r.status_code != 204:
            r.raise_for_status()
        j = r.json() if r.status_code == 200 else {}
        item = j.get("item")
        if not item or item.get("type") != "track":
            cached = {"msg": "Nothing playing"}
        else:
            cached = {"title": item["name"], "artist": item["artists"][0]["name"],
                      "pos": j["progress_ms"] / 1000, "playing": j["is_playing"], "item": item}
        cached_at = time.time()
        return dict(cached)

PAGE = """<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{margin:0;height:100vh;display:flex;flex-direction:column;justify-content:center;
text-align:center;background:#101317;color:#e8edf2;font-family:Roboto,"Segoe UI",sans-serif;
overflow:hidden;padding:0 4vw}
div{margin:2vh 0}#t{font-size:5vmin;color:#7cc0ff}
#a,#c{font-size:6vmin;opacity:.4}#b{font-size:10vmin;font-weight:700}
#f{background:linear-gradient(90deg,#fff var(--p,0%),#59616b var(--p,0%));
-webkit-background-clip:text;background-clip:text;color:transparent}
#bar{position:fixed;left:4vw;right:4vw;bottom:8vh;height:4px;margin:0;background:#2a313a}
#bar i{display:block;height:100%;background:#7cc0ff;transform-origin:left;transform:scaleX(0)}
#time{position:fixed;left:0;right:0;bottom:1vh;margin:0;font-size:4vmin;opacity:.6}
#bg{position:fixed;inset:-10%;margin:0;z-index:-1;background:center/cover;
filter:blur(24px) brightness(.35)}
#art{position:fixed;left:2vw;top:2vh;width:16vmin;border-radius:2vmin;display:none}
</style><div id="bg"></div><img id="art" alt=""><div id="t"></div><div id="a"></div><div id="b"><span id="f">Loading...</span></div><div id="c"></div><div id="bar"><i></i></div><div id="time"></div>
<script>
let s={},at=0;
const set=(id,v)=>{
  const e=document.getElementById(id);v=v||"";
  if(e.textContent===v)return;
  e.textContent=v;
  if(id==="time")return;
  (id==="f"?e.parentNode:e).animate([{opacity:0,transform:"translateY(4vh)",offset:0}],
    {duration:id==="t"?700:400,easing:"cubic-bezier(.2,.7,.2,1)"});
};
async function poll(){
  try{s=await(await fetch("now",{cache:"no-store"})).json();at=Date.now()}
  catch(e){s={msg:"Can't reach your PC"}}
  setTimeout(poll,3000);
}
let art="";
function draw(){
  if((s.art||"")!==art){
    art=s.art||"";
    const c=document.getElementById("art");
    c.src=art; c.style.display=art?"block":"none";
    document.getElementById("bg").style.backgroundImage=art?"url('"+art+"')":"";
  }
  const l=s.lines||[],p=(s.pos||0)+(s.playing?(Date.now()-at)/1000:0);
  let i=-1; while(i+1<l.length&&l[i+1][0]<=p+0.25)i++;
  set("t",s.title?s.title+" - "+s.artist:"");
  set("a",i>0?l[i-1][1]:"");
  set("f",s.msg||(l.length?(i<0?"...":l[i][1]||"..."):"No synced lyrics"));
  if(s.msg!=="Nothing playing")set("c",l[i+1]?l[i+1][1]:"");
  const end=l[i+1]?l[i+1][0]:(i>=0?l[i][0]+4:0);
  const dur=i<0?1:Math.max(.3,Math.min((end-l[i][0])*.95,1+l[i][1].length*.15));
  const done=s.msg||!l.length?1:i<0?0:Math.min(1,Math.max(0,(p-l[i][0])/dur));
  document.getElementById("f").style.setProperty("--p",done*100+"%");
  const n=s.len||0,m=x=>Math.floor(x/60)+":"+String(Math.floor(x%60)).padStart(2,"0");
  document.querySelector("#bar i").style.transform="scaleX("+(n?Math.min(1,p/n):0)+")";
  set("time",n?m(Math.min(p,n))+" / "+m(n):"");
  if(s.msg==="Nothing playing"){
    const d=new Date();
    set("f",d.toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"}));
    set("c",d.toLocaleDateString("en-GB",{weekday:"long",day:"numeric",month:"long"}));
  }
  document.getElementById("bar").style.display=n?"block":"none";
  requestAnimationFrame(draw);
}
draw();
poll();
</script>"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, code, body, kind="text/html"):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        query = parse_qs(url.query)
        try:
            if url.path == "/callback" and pending and query.get("state") == [pending["state"]]:
                token({"grant_type": "authorization_code", "code": query["code"][0],
                       "redirect_uri": REDIRECT, "code_verifier": pending["verifier"]})
                pending.clear()
                return self.reply(200, "Signed in. You can close this tab.")
            if url.path == f"/{cfg['key']}/":
                return self.reply(200, PAGE)
            if url.path == f"/{cfg['key']}/now":
                data = now()
                item = data.pop("item", None)
                if item:
                    data = {**data, "len": item["duration_ms"] / 1000, "lines": find_lyrics(item),
                            "art": (item["album"]["images"] or [{"url": ""}])[0]["url"]}
                return self.reply(200, json.dumps(data), "application/json")
            self.reply(404, "Not found")
        except Exception:
            self.reply(200, json.dumps({"msg": "Connection problem, retrying..."}), "application/json")

if "client_id" not in cfg:
    cfg["client_id"] = input("Paste your Spotify Client ID and press Enter: ").strip()
cfg.setdefault("key", secrets.token_urlsafe(16))
save()
LINK.write_text(f"Add this to the end of your Tailscale address:\n/{cfg['key']}/\n")

server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
if "refresh" not in cfg:
    pending = {"state": secrets.token_urlsafe(16), "verifier": secrets.token_urlsafe(64)}
    challenge = base64.urlsafe_b64encode(
        hashlib.sha256(pending["verifier"].encode()).digest()).decode().rstrip("=")
    webbrowser.open("https://accounts.spotify.com/authorize?" + urlencode({
        "client_id": cfg["client_id"], "response_type": "code", "redirect_uri": REDIRECT,
        "scope": "user-read-currently-playing", "state": pending["state"],
        "code_challenge_method": "S256", "code_challenge": challenge}))
print(f"Running. Test on this PC: http://127.0.0.1:{PORT}/{cfg['key']}/")
server.serve_forever()
