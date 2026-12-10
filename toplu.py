"""hedefler.csv (ilk30) -> isletmeler/<slug>.json + ~/Desktop/Web-Esnaf-Demolari/<grup>/<ad>/index.html + genel bakış.
Kullanım: python3 toplu.py   (yeni aday eklenince tekrar çalıştır)"""
import csv, json, re, html, shutil
from pathlib import Path
import build

ROOT = Path(__file__).parent
MASA = Path.home() / "Desktop" / "Esnaf-Demolar"
GRUP = {"berber": "1-Berber", "kuaför": "2-Kuafor-Guzellik", "güzellik salonu": "2-Kuafor-Guzellik", "tırnak salonu": "3-Tirnak",
        "terzi": "4-Terzi", "pastane": "5-Kafe-Pastane-Restoran", "kafe": "5-Kafe-Pastane-Restoran", "restoran": "5-Kafe-Pastane-Restoran",
        "veteriner": "6-Veteriner-Pet", "pet kuaför": "6-Veteriner-Pet"}
AMAC = {"randevu": "randevu formu (WhatsApp)", "rezervasyon": "masa rezervasyonu (WhatsApp)", "siparis": "WhatsApp sipariş",
        "foto": "fotoğrafla fiyat al", "ara": "tek dokunuşla arama"}
ATLA = {"Joseva Barber Studio"}  # satıldı; diş kliniği: sağlık reklam kuralları yüzünden demo yok
TR = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")


def slug(ad):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", ad.translate(TR).lower())).strip("-")[:40]


def main():
    satir = []
    for r in csv.DictReader(open(ROOT / "hedefler.csv")):
        if r["ilk30"] != "True" or r["ad"] in ATLA or r["kat"] == "diş kliniği":
            continue
        kat = "pet kuaför" if r["kat"] == "veteriner" and "kuaför" in r["ad"].lower() else r["kat"]
        ad = re.sub(r"\s*[|/]\s*(Beşiktaş|Etiler)\s*$", "", r["ad"]).strip()
        d = {"ad": ad, "slug": slug(ad), "kat": kat, "tel": r["tel"], "adres": r["adres"], "puan": r["puan"], "tema": True,
             "_kaynak": "Google Haritalar (hedefler.csv); hizmet listesi örnek, saatler onaylanacak"}
        p = ROOT / "isletmeler" / f"{d['slug']}.json"
        if p.exists():  # elle düzenlenmiş veri varsa koru, sadece tema aç
            d = {**json.loads(p.read_text()), "tema": True}
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1))
        klasor = MASA / GRUP[kat] / re.sub(r'[/:"]', "-", ad)
        build.build(p, klasor)
        medya = ROOT / "medya" / d["slug"]  # ajanların indirdiği gerçek fotoğraflar; json'da "foto": "hero.jpg"
        if medya.is_dir():
            shutil.copytree(medya, klasor, dirs_exist_ok=True)
        satir.append((GRUP[kat], kat, ad, d.get("puan", ""), d["tel"], klasor.relative_to(MASA).as_posix(), build.TEMA[kat][0]))
    satir.sort()
    kart = "".join(
        f'<li><a href="{html.escape(y)}/index.html"><b>{html.escape(a)}</b><span>{html.escape(k)} · Google {html.escape(str(pu))} · {AMAC[m]}</span></a></li>'
        for g, k, a, pu, t, y, m in satir)
    (MASA / "index.html").write_text(f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Esnaf demoları, Beşiktaş</title><style>body{{font:16px/1.5 system-ui,sans-serif;margin:0;padding:32px;max-width:960px;margin-inline:auto;color:#1a1a1a}}
h1{{font-size:2rem;margin:0 0 4px}}p{{color:#555}}ul{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}}
a{{display:grid;gap:4px;padding:16px;border:1px solid #ddd;border-radius:12px;text-decoration:none;color:inherit}}a:hover{{border-color:#1a1a1a}}span{{color:#555;font-size:.875rem}}</style></head>
<body><h1>Esnaf demoları</h1><p>{len(satir)} işletme, Beşiktaş. Hazırlayan: Egehan Mertoğlu, öğrenci geliştirici.</p><ul>{kart}</ul></body></html>""")
    with open(MASA / "liste.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["grup", "kategori", "isletme", "google_puan", "tel", "klasor", "site_amaci"]); w.writerows(satir)
    print(len(satir), "demo ->", MASA)


if __name__ == "__main__":
    assert slug("Örnek Terzi Ali Usta") == "ornek-terzi-ali-usta" and slug("The tailor’s") == "the-tailor-s"
    main()
