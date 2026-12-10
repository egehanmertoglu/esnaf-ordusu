"""~/Desktop/Web-Premium-Demolar/index.html: premium demoların genel bakış sayfası. Kullanım: python3 premium_genel.py"""
import html
from pathlib import Path
from urllib.parse import quote

M = Path.home() / "Desktop" / "Premium-Demolar"
kart = []
for d in sorted(p for p in M.iterdir() if (p / "index.html").exists()):
    u = quote(d.name)
    ek = "".join(f' <a href="{u}/{f}">{t}</a>' for f, t in (("karsilastirma.txt", "Karşılaştırma"), ("mevcut_site_mobil.png", "Eski site")) if (d / f).exists())
    kart.append(f'<li><a class="k" href="{u}/index.html"><img src="{u}/mobil.png" alt="" loading="lazy"><b>{html.escape(d.name)}</b></a>'
                f'<span>{ek or "Yeni site"}</span></li>')
(M / "index.html").write_text(f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Premium demolar</title><style>body{{margin:0;padding:40px 24px;background:#0d0d10;color:#eee;font:16px/1.5 system-ui,sans-serif}}main{{max-width:1200px;margin:auto}}
h1{{font-size:2.2rem;margin:0}}p{{color:#aaa}}ul{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:20px}}
.k{{display:grid;gap:8px;color:inherit;text-decoration:none}}img{{width:100%;aspect-ratio:9/16;object-fit:cover;object-position:top;border-radius:12px;border:1px solid #333}}
span a{{color:#c9a96e;font-size:.875rem;margin-right:8px}}</style></head><body><main><h1>Premium demolar</h1>
<p>{len(kart)} işletme, Beşiktaş. Hazırlayan: Egehan Mertoğlu, öğrenci geliştirici.</p><ul>{''.join(kart)}</ul></main></body></html>""")
print(len(kart), "kart ->", M / "index.html")
