"""İşletme JSON -> demos/<slug>/index.html.  Kullanım: python3 build.py isletmeler/*.json   |  python3 build.py --test"""
import html, json, re, sys, urllib.parse
from pathlib import Path

ROOT = Path(__file__).parent
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
HIZMET = {  # fiyat yok: müşteriden gelmeden fiyat yazılmaz
    "berber": ["Saç kesimi", "Sakal tıraşı", "Saç ve sakal", "Çocuk tıraşı", "Cilt bakımı"],
    "kuaför": ["Kesim ve fön", "Boya", "Röfle ve balyaj", "Keratin bakım", "Gelin saçı"],
    "güzellik salonu": ["Cilt bakımı", "Lazer epilasyon", "Kaş ve kirpik", "Kalıcı makyaj", "Manikür ve pedikür"],
    "tırnak salonu": ["Kalıcı oje", "Protez tırnak", "Manikür", "Pedikür", "Nail art"],
    "terzi": ["Paça ve kol kısaltma", "Daraltma ve genişletme", "Fermuar değişimi", "Kişiye özel dikim", "Tamir"],
    "veteriner": ["Muayene", "Aşı", "Kısırlaştırma", "Pet kuaför", "Mama ve aksesuar"],
    "pet kuaför": ["Yıkama ve kurutma", "Tüy kesimi", "Tırnak kesimi", "Kulak temizliği", "Tüy açma ve tarama"],
    "pastane": ["Doğum günü pastası", "Butik pasta", "Kurabiye ve kuru pasta", "Tatlı", "Kahvaltılık"],
    "kafe": ["Kahve", "Soğuk içecekler", "Tatlı", "Sandviç", "Paket servis"],
    "restoran": ["Ana yemekler", "Makarna", "Salata", "Tatlı", "Paket servis"],
}
# kategori -> sitenin ana işi (amac) + görünüm. renk: accent oklch; font: Google Fonts sorgusu, ad, ağırlık
TEMA = {
    "berber": ("randevu", "42% 0.1 255", "Space+Grotesk:wght@500;700", "Space Grotesk", 700),
    "kuaför": ("randevu", "45% 0.12 340", "Playfair+Display:wght@500;700", "Playfair Display", 700),
    "güzellik salonu": ("randevu", "52% 0.11 15", "DM+Serif+Display", "DM Serif Display", 400),
    "tırnak salonu": ("randevu", "56% 0.16 350", "Outfit:wght@500;700", "Outfit", 700),
    "pet kuaför": ("randevu", "52% 0.1 200", "Fredoka:wght@500;700", "Fredoka", 700),
    "terzi": ("foto", "42% 0.12 20", "Fraunces:wght@500;700", "Fraunces", 700),
    "pastane": ("siparis", "48% 0.09 55", "Playfair+Display:wght@500;700", "Playfair Display", 700),
    "kafe": ("siparis", "40% 0.06 60", "Bricolage+Grotesque:wght@500;700", "Bricolage Grotesque", 700),
    "restoran": ("rezervasyon", "50% 0.17 32", "DM+Serif+Display", "DM Serif Display", 400),
    "veteriner": ("ara", "48% 0.11 160", "Manrope:wght@500;800", "Manrope", 800),
}
ARALIK = ["Sabah (10-13)", "Öğlen (13-17)", "Akşam (17 sonrası)"]


def istek_formu(amac, hizmet):
    """Randevu/rezervasyon isteği: alanları WhatsApp mesajına çevirir (sunucu yok)."""
    if amac == "randevu":
        secim = "".join(f"<option>{e(h['ad'])}</option>" for h in hizmet)
        alanlar = (f'<label>Hizmet<select name="Hizmet">{secim}</select></label>'
                   '<label>Gün<input type="date" name="Gün" required></label>'
                   f'<label>Saat<select name="Saat">{"".join(f"<option>{a}</option>" for a in ARALIK)}</select></label>')
        on, baslik, dugme = "randevu almak istiyorum", "Randevu iste", "WhatsApp’tan randevu iste"
    elif amac == "rezervasyon":
        alanlar = ('<label>Kişi<select name="Kişi">' + "".join(f"<option>{i}</option>" for i in range(1, 9)) + "</select></label>"
                   '<label>Gün<input type="date" name="Gün" required></label><label>Saat<input type="time" name="Saat" value="20:00" required></label>')
        on, baslik, dugme = "masa ayırtmak istiyorum", "Masa ayırt", "WhatsApp’tan rezervasyon yap"
    else:
        return ""
    return (f'<section class="container" id="istek"><h2>{baslik}</h2><form class="istek" data-on="{on}">{alanlar}'
            f'<button class="btn btn--primary" type="submit">{dugme}</button></form>'
            '<p class="muted">Bilgiler WhatsApp mesajı olarak hazırlanır, göndermeden önce görürsün.</p></section>')


def tema_css(kat):
    t = TEMA.get(kat)
    if not t:
        return "", ""
    font = f'<link href="https://fonts.googleapis.com/css2?family={t[2]}&display=swap" rel="stylesheet">'
    css = (f":root{{--color-accent:oklch({t[1]});--color-focus:oklch({t[1]});--font-display:\"{t[3]}\",\"Epilogue\",system-ui,sans-serif;--font-body:\"Epilogue\",system-ui,sans-serif;--display-weight:{t[4]};}}"
           "h1,h2,.wordmark{font-family:var(--font-display);font-weight:var(--display-weight)}"
           ".btn--primary{background:var(--color-accent);border-color:var(--color-accent);color:var(--color-accent-ink)}.btn--primary:hover{background:var(--color-accent);filter:brightness(1.1)}"
           ".hero{border-top:6px solid var(--color-accent)}.tag--puan{background:var(--color-paper-3);color:var(--color-ink)}"
           ".istek{display:grid;grid-template-columns:repeat(auto-fit,minmax(11rem,1fr));gap:var(--space-md);align-items:end;margin-block:var(--space-lg) var(--space-sm)}"
           ".istek label{display:grid;gap:var(--space-2xs);color:var(--color-ink-2)}.istek select,.istek input{font:inherit;min-height:48px;padding-inline:var(--space-sm);border:1px solid var(--color-rule);border-radius:var(--radius-card);background:var(--color-paper);color:var(--color-ink)}"
           ".adimlar{counter-reset:a;list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:var(--space-lg)}.adimlar li{counter-increment:a;border-top:2px solid var(--color-accent);padding-top:var(--space-sm)}.adimlar li::before{content:counter(a);display:block;font-family:var(--font-display);font-size:var(--text-2xl);color:var(--color-accent)}"
           ".ara-bar{display:none}@media (max-width:720px){.ara-bar{display:flex;position:fixed;inset:auto 0 0 0;z-index:var(--z-sticky);justify-content:center;padding:var(--space-sm);background:var(--color-accent);color:var(--color-accent-ink);font-weight:700;text-decoration:none;min-height:56px;align-items:center}body{padding-bottom:56px}}")
    return font, f"<style>{css}</style>"
e = lambda s: html.escape(str(s), quote=True)


def kontrol(d):
    for k in ("ad", "slug", "kat", "tel", "adres"):
        assert d.get(k), f"eksik alan: {k}"
    assert re.fullmatch(r"[a-z0-9-]+", d["slug"]), "slug: küçük harf, rakam, tire"
    wa = re.sub(r"\D", "", d["tel"]).lstrip("0")
    assert len(wa) == 10 and wa[0] == "5", f"WhatsApp için cep no gerekli: {d['tel']}"
    assert all(g in GUNLER for g in d.get("saatler", {})), "saatler anahtarı gün adı olmalı"
    return "90" + wa


def sayfa(d):
    wa = kontrol(d)
    amac = TEMA.get(d["kat"], ("randevu",))[0]
    mesaj = urllib.parse.quote(f"Merhaba, {d['ad']} için " + {"siparis": "sipariş vermek istiyorum.", "foto": "tadilat fiyatı öğrenmek istiyorum, fotoğrafını gönderiyorum.", "ara": "bilgi almak istiyorum.", "rezervasyon": "rezervasyon yapmak istiyorum."}.get(amac, "randevu almak istiyorum."))
    randevu = d.get("randevu_url") or f"https://wa.me/{wa}?text={mesaj}"  # mevcut randevu sistemi (Planla, Fresha) varsa onu kullan
    q = urllib.parse.quote(f"{d['ad']}, {d['adres']}")
    cumle = d.get("cumle") or f"{d.get('tur', d['kat'].capitalize())}, {d.get('semt', 'Beşiktaş')}."
    hizmet = d.get("hizmetler") or [{"ad": h} for h in HIZMET.get(d["kat"], [])]
    saat = d.get("saatler", {})
    def satir(h):
        ad = f'<a href="{e(h["link"])}">{e(h["ad"])}</a>' if h.get("link") else e(h["ad"])
        fiyat = f'<span class="fiyat">{e(h["fiyat"])}</span>' if h.get("fiyat") else ""
        return f'<li><span class="ad">{ad}</span>{fiyat}</li>'
    li_h = "".join(satir(h) for h in hizmet)
    li_s = "".join(f'<li data-gun="{i}"><span>{g}</span><span class="saat">{e(saat[g])}</span></li>' for i, g in enumerate(GUNLER) if g in saat)
    foto = d.get("foto")
    font, stil = tema_css(d["kat"]) if d.get("tema") else ("", "")
    form = istek_formu(amac, hizmet) if d.get("tema") and not d.get("randevu_url") else ""
    ana = {"randevu": ("#istek" if form else randevu, "Randevu al"), "rezervasyon": ("#istek" if form else randevu, "Masa ayırt"),
           "siparis": (randevu, "WhatsApp’tan sipariş ver"), "foto": (randevu, "Fotoğraf gönder, fiyat al"), "ara": (f"tel:+{wa}", "Hemen ara")}[amac]
    puan = f'<span class="tag tag--puan">Google puanı {e(str(d["puan"]).replace(".", ","))}</span> ' if d.get("puan") else ""
    adim = ('<section class="container"><h2>Nasıl çalışır</h2><ol class="adimlar"><li>Kıyafetin fotoğrafını WhatsApp’tan gönder.</li>'
            '<li>Fiyatı ve teslim gününü öğren.</li><li>Kıyafeti dükkana getir.</li></ol></section>') if amac == "foto" and d.get("tema") else ""
    ornek = '<p class="muted">Liste örnektir, işletmeyle birlikte güncellenecek.</p>' if d.get("tema") and not d.get("hizmetler") else ""
    not_ = f'<div class="note"><div class="container">Bu sayfa {e(d["ad"])} için hazırlanmış bir önizlemedir.</div></div>' if d.get("onizleme", True) else ""
    return f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(d['ad'])} | {e(d.get('semt', 'Beşiktaş'))}</title><meta name="description" content="{e(cumle)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Epilogue:wght@400;600;700&family=IBM+Plex+Mono:wght@400&display=swap" rel="stylesheet">
{font}<link rel="stylesheet" href="style.css">{stil}</head><body>
{not_}
<header class="container nav"><a class="wordmark" href="#">{e(d['ad'])}</a><a class="btn btn--primary" href="https://wa.me/{wa}?text={mesaj}">WhatsApp’tan yaz</a></header>
<main>
<div class="container hero{' hero--foto' if foto else ''}"><div>
<p>{puan}{'<span class="tag tag--out" id="durum">Çalışma saatleri aşağıda</span>' if saat else ''}</p>
<h1>{e(d['ad'])}</h1><p class="lead">{e(cumle)}</p>
<div class="actions"><a class="btn btn--primary" href="{e(ana[0])}">{ana[1]}</a><a class="btn" href="https://www.google.com/maps/dir/?api=1&destination={q}">Yol tarifi</a><a class="btn" href="tel:+{wa}">Ara</a>{f'<a class="btn" href="{e(d["instagram"])}">Instagram</a>' if d.get("instagram") else ''}</div>
</div>{f'<div data-slot="hero"><img class="photo" src="{e(foto)}" alt="{e(d["ad"])}"></div>' if foto else ''}</div>
{f'<section class="container"><h2>Hizmetler</h2><ul class="ruled">{li_h}</ul>{ornek}</section>' if li_h else ''}
{form}{adim}
<section class="container cols">
{f'<div><h2>Çalışma saatleri</h2><ul class="ruled" id="saatler">{li_s}</ul></div>' if li_s else ''}
<div><h2>Nerede</h2><p>{e(d['adres'])}</p><p><a href="tel:+{wa}">{e(d['tel'])}</a></p></div>
</section>
<section class="container"><iframe class="harita" title="{e(d['ad'])} harita" loading="lazy" src="https://maps.google.com/maps?q={q}&output=embed"></iframe></section>
</main>
{f'<a class="ara-bar" href="tel:+{wa}">Hemen ara: {e(d["tel"])}</a>' if amac == "ara" and d.get("tema") else ''}
<footer class="container mast"><span>{e(d['ad'])}, {e(d.get('semt', 'Beşiktaş'))}</span><span>Site: Egehan Mertoğlu</span></footer>
<script>document.querySelectorAll('form.istek').forEach(f => f.addEventListener('submit', ev => {{ ev.preventDefault();
 const p=[...f.elements].filter(x=>x.name).map(x=>x.name+': '+x.value).join(', ');
 location.href='https://wa.me/{wa}?text='+encodeURIComponent('Merhaba, {e(d["ad"])} için '+f.dataset.on+'. '+p); }}));</script>
<script>(() => {{ const S={json.dumps(saat, ensure_ascii=False)}, G={json.dumps(GUNLER, ensure_ascii=False)};
 const now=new Date(new Date().toLocaleString('en-US',{{timeZone:'Europe/Istanbul'}})); const g=G[(now.getDay()+6)%7];
 const row=document.querySelector(`#saatler li[data-gun="${{G.indexOf(g)}}"]`); if(row) row.classList.add('bugun');
 const m=(S[g]||'').match(/(\\d\\d):(\\d\\d)\\s*-\\s*(\\d\\d):(\\d\\d)/); if(!m){{ if(S[g]) document.getElementById('durum').textContent='Bugün kapalı'; return; }}
 const t=now.getHours()*60+now.getMinutes(), a=+m[1]*60+ +m[2], b=+m[3]*60+ +m[4]; const el=document.getElementById('durum');
 if(t>=a&&t<b){{el.textContent='Şu an açık, kapanış '+m[3]+':'+m[4]; el.className='tag tag--in';}} else el.textContent='Şu an kapalı, bugün '+S[g];
}})();</script>
</body></html>"""


def build(p, out=None):
    d = json.loads(Path(p).read_text())
    out = Path(out) if out else ROOT / "demos" / d["slug"]
    out.mkdir(parents=True, exist_ok=True)
    # tek dosya: WhatsApp'tan gönderilen index.html CSS'siz kalmasın
    stil = (ROOT / "sablon" / "style.css").read_text()
    damga = stil[: stil.index("@import")]  # Hallmark damgası CSS'in ilk satırı olmalı
    css = damga + "\n".join(re.sub(r'@import url\("\./(tokens|base)\.css"\);', "", (ROOT / "sablon" / c).read_text()) for c in ("tokens.css", "base.css", "style.css"))
    (out / "index.html").write_text(sayfa(d).replace('<link rel="stylesheet" href="style.css">', f"<style>\n{css}\n</style>"))
    return out / "index.html"


def test():
    d = {"ad": "A&B <x>", "slug": "ab", "kat": "berber", "tel": "0555 000 00 00", "adres": "Türkali", "saatler": {"Pazartesi": "11:00 - 21:00"}}
    s = sayfa(d)
    assert "wa.me/905550000000" in s and "A&amp;B &lt;x&gt;" in s and "<x>" not in s
    s2 = sayfa({**d, "randevu_url": "https://planla.co/x", "hizmetler": [{"ad": "Kesim", "fiyat": "950 TL", "link": "https://planla.co/x/k"}]})
    assert 'href="https://planla.co/x">Randevu al' in s2 and 'href="https://planla.co/x/k">Kesim</a>' in s2 and "950 TL" in s2
    for bad in ({**d, "tel": "0212 283 42 23"}, {**d, "slug": "A B"}, {**d, "saatler": {"Mon": "1"}}):
        try: sayfa(bad); raise SystemExit("kontrol kaçırdı")
        except AssertionError: pass
    t = sayfa({**d, "tema": True, "puan": "4.9"})
    assert 'id="istek"' in t and "Google puanı 4,9" in t and "Space Grotesk" in t and 'href="#istek">Randevu al' in t
    v = sayfa({**d, "tema": True, "kat": "veteriner"})
    assert 'href="tel:+905550000000">Hemen ara' in v and "ara-bar" in v and 'id="istek"' not in v
    tz = sayfa({**d, "tema": True, "kat": "terzi"})
    assert "Nasıl çalışır" in tz and "Fotoğraf gönder" in tz
    assert 'id="istek"' in sayfa({**d, "tema": True, "kat": "restoran"}) and "Masa ayırt" in sayfa({**d, "tema": True, "kat": "restoran"})
    assert "Space Grotesk" not in s and 'id="durum"' in s, "tema yoksa eski görünüm"
    assert '"Epilogue",system-ui' in t and 'href="https://instagram.com/x">Instagram' in sayfa({**d, "instagram": "https://instagram.com/x"})
    print("test ok")


if __name__ == "__main__":
    test() if sys.argv[1:] == ["--test"] else [print(build(p)) for p in sys.argv[1:]]
