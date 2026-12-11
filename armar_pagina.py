"""Arma la página de descargas (index.html) y deja en subida/ un enlace duro de cada video
con nombre simple, para subirlos como archivos del Release 'videos' de GitHub."""
import glob, os, re, unicodedata, datetime, json

AQUI = os.path.dirname(os.path.abspath(__file__))
VF = os.path.join(AQUI, "..", "VIDEO FINAL")
REPO = "Jesusteama-w/hechura-videos"
BASE = f"https://github.com/{REPO}/releases/download/videos/"

def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()

def grupo(n):
    if n.startswith("Asi la vivi"): return "Así la viví yo"
    if n.startswith("Hechura"): return "Hechura — cortometraje"
    return "Rollo 358 recuerdos"

videos = []
for p in glob.glob(os.path.join(VF, "*.mp4")):
    n = os.path.splitext(os.path.basename(p))[0]
    s = slug(n) + ".mp4"
    dst = os.path.join(AQUI, "subida", s)
    if not os.path.exists(dst):
        os.link(p, dst)
    st = os.stat(p)
    videos.append(dict(n=n, s=s, mb=st.st_size / 1e6, t=st.st_mtime, g=grupo(n)))

# los "liviano" se juntan con su versión completa
principales = [v for v in videos if "liviano" not in v["n"]]
for v in principales:
    base = re.sub(r"\)$", "", v["n"])
    v["liv"] = next((w for w in videos if "liviano" in w["n"] and
                     (w["n"].startswith(v["n"] + " (liviano") or w["n"].startswith(v["n"] + " - liviano")
                      or w["n"] == base + ", liviano)")), None)
usados = {v["liv"]["s"] for v in principales if v["liv"]}
sueltos = [dict(w, liv=None) for w in videos if "liviano" in w["n"] and w["s"] not in usados]
todos = principales + sueltos

orden = ["Rollo 358 recuerdos", "Hechura — cortometraje", "Así la viví yo"]
html_grupos = []
for g in orden:
    vs = sorted([v for v in todos if v["g"] == g], key=lambda v: -v["t"])
    tarjetas = []
    for i, v in enumerate(vs):
        fecha = datetime.datetime.fromtimestamp(v["t"]).strftime("%d/%m %H:%M")
        ver = v["liv"] or v
        nuevo = ' <span class="nuevo">último</span>' if i == 0 else ""
        botones = f'<a class="btn" href="{BASE}{v["s"]}" download>Descargar ({v["mb"]:.0f} MB)</a>'
        if v["liv"]:
            botones += f'<a class="btn sec" href="{BASE}{v["liv"]["s"]}" download>Versión liviana ({v["liv"]["mb"]:.0f} MB)</a>'
        tarjetas.append(f'''<article>
<video controls preload="none" src="{BASE}{ver["s"]}"></video>
<h3>{v["n"]}{nuevo}</h3><p class="f">Intento #{len(vs) - i} · {fecha}</p>
<div class="b">{botones}</div></article>''')
    html_grupos.append(f'<section><h2>{g}</h2><div class="grilla">{"".join(tarjetas)}</div></section>')

html = f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hechura — todos los intentos</title>
<style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}
body{{margin:0;background:#07070a;color:#ece8df;font:16px/1.5 system-ui,sans-serif}}
header{{padding:72px 24px 32px;text-align:center}}
h1{{font:italic 400 clamp(36px,6vw,72px)/1.05 "Times New Roman",serif;letter-spacing:.06em;margin:0}}
header p{{color:#9a958c;margin:14px auto 0;max-width:620px}}
section{{max-width:1200px;margin:0 auto;padding:24px}}
h2{{font:italic 400 30px "Times New Roman",serif;letter-spacing:.08em;border-bottom:1px solid #222;padding-bottom:10px}}
.grilla{{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:22px}}
article{{background:#101015;border:1px solid #1d1d24;border-radius:10px;overflow:hidden}}
video{{width:100%;aspect-ratio:16/9;background:#000;display:block}}
h3{{font-size:17px;margin:14px 16px 2px}}.f{{color:#8a857c;font-size:13px;margin:0 16px}}
.b{{display:flex;flex-wrap:wrap;gap:8px;padding:14px 16px 18px}}
.btn{{background:#ece8df;color:#07070a;text-decoration:none;padding:8px 14px;border-radius:6px;font-size:14px;font-weight:600}}
.btn.sec{{background:transparent;color:#ece8df;border:1px solid #444}}
.nuevo{{font-size:11px;background:#c9a35a;color:#07070a;border-radius:4px;padding:2px 6px;vertical-align:middle;margin-left:6px}}
footer{{text-align:center;color:#666;padding:40px;font-size:13px}}
</style></head><body>
<header><h1>Hechura</h1><p>Todos los intentos del proyecto: el cortometraje, el rollo de los 358 recuerdos y "Así la viví yo". Cada video se puede ver acá o descargar.</p></header>
{"".join(html_grupos)}
<footer>Efesios 2:10</footer></body></html>'''
open(os.path.join(AQUI, "index.html"), "w", encoding="utf-8").write(html)
json.dump([v["s"] for v in videos], open(os.path.join(AQUI, "subida", "lista.json"), "w"))
print(len(videos), "videos,", len(todos), "tarjetas")
