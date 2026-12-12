#!/usr/bin/env python3
"""Složi javne stranice weba (public/*.html) iz zajedničkog zaglavlja, podnožja i sadržaja svake stranice.

Pokreni iz korijena projekta:  python3 scripts/stranice/build.py
Mijenjaj tekst ovdje, ne u public/*.html, jer se te datoteke prepišu.
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
WIDGET = (HERE / "rezervacija-widget.html").read_text(encoding="utf-8").strip()
DIALOGS = (HERE / "dijalozi.html").read_text(encoding="utf-8").strip()

NAV = [
    ("/microblading", "Microblading"),
    ("/usluge", "Usluge"),
    ("/njega", "Njega"),
    ("/radovi", "Radovi"),
    ("/o-meni", "O meni"),
    ("/kontakt", "Kontakt"),
]


PEAK = 0.618  # najviša točka obrve dijeli dužinu u omjeru zlatnog reza


BROW_D = (  # obrva u okviru 440 × 106: zaobljena glava, luk na 0,618 širine, šiljasti rep
    "M2 92C0 72 22 58 62 51C140 37 226 9 272 6C324 3 398 38 440 80"
    "C396 54 334 31 284 30C228 31 142 62 74 88C42 99 4 108 2 92Z"
)


def brow_path(x0, x1, base, lift, thick):
    """Obrva skalirana na širinu x0–x1; base je donji rub glave, lift visina luka."""
    sx = (x1 - x0) / 440
    sy = (lift + thick) / 100
    return f'{BROW_D}" transform="translate({x0} {base - 104 * sy:.1f}) scale({sx:.4f} {sy:.4f})'


# Obrva dlaka po dlaka, bez podloge (ista kao u prijedlogu loga od 9. 12. 2026.).
# Koordinate oko 0..480 x 0..115; dlačice idu od glave prema repu.
_DATA = Path(__file__).parent / "data"
HAIR_CLIP = (_DATA / "obrva_oblik.txt").read_text().strip()
HAIRS = [h for h in (_DATA / "obrva_dlacice.txt").read_text().split("\n") if h.strip()]


def hair_brow(cid, x, y, scale, sw=2.3, animate=False, total_ms=2200, start_ms=600, color="#E6B1A5"):
    n = len(HAIRS)
    if animate:
        paths = "".join(
            f'<path pathLength="1" style="--d:{start_ms + int(i * total_ms / n)}ms" d="{h}"/>'
            for i, h in enumerate(HAIRS)
        )
    else:
        paths = f'<path d="{" ".join(HAIRS)}"/>'
    return (
        f'<g transform="translate({x},{y}) scale({scale})">'
        f'<defs><clipPath id="{cid}"><path d="{HAIR_CLIP}"/></clipPath></defs>'
        f'<g class="hairs" clip-path="url(#{cid})" fill="none" stroke="{color}" '
        f'stroke-width="{sw}" stroke-linecap="round">{paths}</g></g>'
    )


def hero_art():
    x0, x1 = 40, 480
    xp = x0 + (x1 - x0) * PEAK
    guides = "".join(
        f'<line class="g" x1="{x:.0f}" y1="70" x2="{x:.0f}" y2="290" stroke="#9C9A99" stroke-dasharray="2 6"/>'
        for x in (x0, xp, x1)
    )
    sc = (x1 - x0) / 474
    return (
        '<svg class="brow-art crta" viewBox="0 0 520 360" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">'
        f'{guides}<line class="g" x1="{x0}" y1="290" x2="{x1}" y2="290" stroke="#9C9A99" stroke-width=".8"/>'
        f'{hair_brow("hb-hero", x0 - 6 * sc, 120, round(sc, 4), sw=2.5, animate=True)}</svg>'
    )


HERO_BROW = hero_art()
SMALL_BROW = (
    '<svg viewBox="0 0 490 125" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">'
    f'{hair_brow("hb-orn", 4, 4, 1, sw=2.6)}</svg>'
)


def ratio_svg():
    """Obrva s oznakama početka, luka i kraja (mjerenje prema zlatnom rezu)."""
    x0, x1 = 30, 410
    xp = x0 + (x1 - x0) * PEAK
    sc = round((x1 - x0) / 468, 4)
    brow = hair_brow("hb-ratio", round(x0 - 6 * sc, 1), round(95 - 3 * sc, 1), sc, sw=2.6, color="#C98B7F")
    lines = "".join(
        f'<line x1="{x:.0f}" y1="40" x2="{x:.0f}" y2="214" stroke="#9C9A99" stroke-dasharray="3 5"/>'
        f'<text x="{x:.0f}" y="238" text-anchor="middle">{t}</text>'
        for x, t in ((x0, "početak"), (xp, "luk"), (x1, "kraj"))
    )
    arrows = (
        f'<line x1="{x0}" y1="262" x2="{x1}" y2="262" stroke="#C98B7F"/>'
        f'<line x1="{xp:.0f}" y1="256" x2="{xp:.0f}" y2="268" stroke="#C98B7F"/>'
        f'<text x="{(x0 + xp) / 2:.0f}" y="286" text-anchor="middle">1,618</text>'
        f'<text x="{(xp + x1) / 2:.0f}" y="286" text-anchor="middle">1</text>'
    )
    return (
        '<svg viewBox="0 0 440 300" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Obrva s oznakama početka, luka i kraja u omjeru zlatnog reza">'
        f'<g font-family="Hanken Grotesk, sans-serif" font-size="17" fill="#6E6763">{lines}{arrows}</g>'
        f'{brow}</svg>'
    )


RATIO = ratio_svg()


def header(active):
    links = "\n".join(
        f'        <a href="{href}"{" aria-current=\"page\"" if href == active else ""}>{label}</a>'
        for href, label in NAV
    )
    return f"""  <header class="sp-header">
    <div class="bar">
      <a class="logo" href="/" aria-label="so pure brows, početna"><img src="/assets/logo/sopure_logo_svijetli_usko.svg" alt="so pure brows, Iva Šaravanja" width="138" height="60"></a>
      <nav class="sp-nav" id="sp-nav" aria-label="Glavni izbornik">
{links}
        <a class="btn btn-small" href="/rezerviraj"{" aria-current=\"page\"" if active == "/rezerviraj" else ""}>Rezerviraj</a>
      </nav>
      <button class="menu-btn" type="button" aria-label="Izbornik" aria-expanded="false" aria-controls="sp-nav"><span></span><span></span><span></span></button>
    </div>
  </header>"""


FOOTER = """  <footer class="sp-footer">
    <div class="cols">
      <div>
        <a class="logo" href="/" aria-label="so pure brows, početna"><img src="/assets/logo/sopure_logo_svijetli_usko.svg" alt="so pure brows" width="190" height="83"></a>
        <p>Microblading u Širokom Brijegu.<br>Iva Šaravanja, PhiBrows Artist.</p>
      </div>
      <div>
        <h4>Stranice</h4>
        <ul>
          <li><a href="/microblading">Microblading</a></li>
          <li><a href="/usluge">Usluge i cijene</a></li>
          <li><a href="/njega">Njega nakon tretmana</a></li>
          <li><a href="/radovi">Radovi</a></li>
        </ul>
      </div>
      <div>
        <h4>Salon</h4>
        <ul>
          <li><a href="/o-meni">O meni</a></li>
          <li><a href="/kontakt">Kontakt i lokacija</a></li>
          <li><a href="/rezerviraj">Rezervacija termina</a></li>
        </ul>
      </div>
      <div>
        <h4>Adresa</h4>
        <ul>
          <li>Pobijenih franjevaca 8a</li>
          <li>88220 Široki Brijeg</li>
          <li><a href="tel:+38763160277">063 160 277</a></li>
          <li><a href="/kontakt">Upute do salona</a></li>
        </ul>
      </div>
    </div>
    <div class="legal">
      <span>© <span id="year">2026</span> so pure brows</span>
      <a href="/privatnost">Privatnost</a>
    </div>
  </footer>"""

MENU_JS = """  <script>
    (function () {
      var btn = document.querySelector('.menu-btn');
      var nav = document.getElementById('sp-nav');
      function set(open) { document.body.classList.toggle('menu-open', open); btn.setAttribute('aria-expanded', open ? 'true' : 'false'); }
      btn.addEventListener('click', function () { set(!document.body.classList.contains('menu-open')); });
      nav.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
      document.getElementById('year').textContent = new Date().getFullYear();
      // Sekcije se lagano pojave kad dođu na ekran
      if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
        var io = new IntersectionObserver(function (list) {
          list.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
        }, { rootMargin: '0px 0px -8% 0px' });
        document.querySelectorAll('main > .sec > .wrap, main > .cta-band').forEach(function (el) { el.classList.add('reveal'); io.observe(el); });
      }
    })();
  </script>"""



def photo_band(src, alt, cap, w=1600, h=900, pos="50% 40%"):
    return f"""    <section class="sec photo-band-sec">
      <div class="wrap">
        <figure class="photo-band"><img src="{src}" alt="{alt}" width="{w}" height="{h}" loading="lazy" style="object-position:{pos}"><figcaption>{cap}</figcaption></figure>
      </div>
    </section>

"""


def photo_split(src, alt, label, h2, text, link=None, w=1600, h=900, cls="sec white", portrait=False):
    more = f'\n          <a class="more-link" href="{link[0]}">{link[1]}</a>' if link else ""
    pc = " portrait" if portrait else ""
    return f"""    <section class="{cls}">
      <div class="wrap photo-split{pc}">
        <figure><img src="{src}" alt="{alt}" width="{w}" height="{h}" loading="lazy"></figure>
        <div>
          <span class="label">{label}</span>
          <h2>{h2}</h2>
          <p class="intro">{text}</p>{more}
        </div>
      </div>
    </section>

"""


def page_hero(crumb, label, title, lead):
    crumbs = f'<p class="crumbs"><a href="/">Početna</a> / {crumb}</p>'
    return f"""    <section class="sp-page-hero">
      <div class="inner">
        <div>
          {crumbs}
          <span class="label">{label}</span>
          <h1>{title}</h1>
          <p class="lead">{lead}</p>
        </div>
        <div class="orn">{SMALL_BROW}</div>
      </div>
    </section>"""


def cta(title, text, primary=("/rezerviraj", "Rezervirajte termin"), secondary=None):
    sec = f'<a class="btn btn-outline" href="{secondary[0]}">{secondary[1]}</a>' if secondary else ""
    return f"""    <section class="cta-band">
      <span class="label">so pure brows</span>
      <h2>{title}</h2>
      <p>{text}</p>
      <div class="actions"><a class="btn" href="{primary[0]}">{primary[1]}</a>{sec}</div>
    </section>"""


def faq(items):
    return "\n".join(
        f"          <details><summary>{q}</summary><p>{a}</p></details>" for q, a in items
    )


def page(slug, title, desc, active, body):
    url = "/" if slug == "index" else f"/{slug}"
    return f"""<!doctype html>
<html lang="hr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="theme-color" content="#1C1A1A">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="hr_HR">
  <meta property="og:site_name" content="so pure brows">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="/assets/logo/og-share-logo.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="so pure brows, microblading u Širokom Brijegu">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/assets/logo/favicon_32.png" sizes="32x32">
  <link rel="apple-touch-icon" href="/assets/logo/apple_touch_icon_180.png">
  <link rel="manifest" href="/manifest.webmanifest">
  <link rel="preload" href="/assets/fonts/marcellus-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/css/style.css">
  <link rel="stylesheet" href="/css/site.css">
</head>
<body>
{header(active)}

  <main>
{body}
  </main>

  {DIALOGS}

{FOOTER}
{MENU_JS}
  <script src="/js/booking.js" type="module"></script>
</body>
</html>
"""


# ---------------------------------------------------------------- sadržaj

STEPS = [
    ("Konzultacije", "Razgovaramo o tome kakve obrve želite, pogledamo kožu i prođemo kroz zdravstvena pitanja. Tek tada znamo je li tretman za vas."),
    ("Mjerenje i crtež", "Oblik se mjeri prema proporcijama vašeg lica (zlatni rez) i nacrta olovkom. Ništa ne radimo dok niste zadovoljni crtežom."),
    ("Microblading", "Ručnim alatom se iscrtavaju fine dlačice i pigment unosi u površinski sloj kože. Prije toga se nanosi anestetik."),
    ("Korekcija", "Nakon što koža zacijeli, na korekciji se dorađuju dlačice i boja. Tek nakon nje obrve izgledaju onako kako su zamišljene."),
]


def steps_cards(dark=False):
    return "\n".join(
        f"""          <div class="card"><span class="num">{i}</span><h3>{t}</h3><p>{p}</p></div>"""
        for i, (t, p) in enumerate(STEPS, 1)
    )


HOME = f"""    <section class="sp-hero">
      <div class="inner">
        <div>
          <span class="badge">Microblading · Široki Brijeg</span>
          <h1>Prirodne obrve, <em>dlaka po dlaka.</em></h1>
          <p class="lead">Ja sam Iva Šaravanja, PhiBrows Artist. Fine dlačice crtam ručno, u obliku izmjerenom prema vašem licu, da obrve izgledaju kao vaše, samo urednije.</p>
          <div class="actions">
            <a class="btn" href="/rezerviraj">Rezervirajte termin</a>
            <a class="btn btn-outline" href="/microblading">Kako izgleda tretman</a>
          </div>
        </div>
        <div class="art">
          <span class="ring"></span><span class="ring r2"></span>
          {HERO_BROW}
          <span class="phi">1 : 1,618</span>
        </div>
      </div>
      <a class="scroll-hint" href="#sto-je">Saznajte više</a>
    </section>

    <section class="sec white">
      <div class="wrap split rev">
        <div>
          <span class="label">O meni</span>
          <h2>Iva Šaravanja</h2>
          <p class="note" style="letter-spacing:.2em;text-transform:uppercase;margin-top:-6px">PhiBrows Artist · Široki Brijeg</p>
          <p class="intro">Certificirana sam PhiBrows Artist od prosinca 2026. i jedina u Širokom Brijegu s tim nazivom.</p>
          <a class="more-link" href="/o-meni">Više o meni</a>
        </div>
        <figure class="figure"><img src="/assets/photos/iva_s_certifikatom.jpg" alt="Iva Šaravanja s certifikatom nakon edukacije" width="1451" height="1276" loading="lazy"></figure>
      </div>
    </section>

    <section class="sec" id="sto-je">
      <div class="wrap split">
        <div>
          <span class="label">Microblading</span>
          <h2>Što je <em>microblading?</em></h2>
          <p class="intro">Microblading je tehnika kojom se ručnim alatom crtaju tanke linije nalik pravim dlačicama. Oblik obrva mjeri se prema zlatnom rezu, pa obrve prate proporcije baš vašeg lica.</p>
          <p>Rezultat je polutrajan: pigment s vremenom blijedi, a obrve se po potrebi osvježavaju.</p>
          <a class="more-link" href="/microblading">Sve o tretmanu</a>
        </div>
        <div class="ratio">{RATIO}</div>
      </div>
    </section>

    <section class="sec white">
      <div class="wrap">
        <span class="label">Usluge</span>
        <h2>Od prvog tretmana <em>do osvježenja</em></h2>
        <div class="cards c4">
          <div class="card"><h3>Microblading</h3><p>Prvi tretman: konzultacije, mjerenje, crtež i iscrtavanje dlačica.</p><a class="more-link" href="/usluge">Cijena i trajanje</a></div>
          <div class="card"><h3>Korekcija</h3><p>Dorada nakon što koža zacijeli, nekoliko tjedana poslije prvog tretmana.</p><a class="more-link" href="/usluge">Više</a></div>
          <div class="card"><h3>Osvježenje</h3><p>Kad pigment izblijedi, boja i dlačice se osvježe.</p><a class="more-link" href="/usluge">Više</a></div>
          <div class="card"><h3>Konzultacije</h3><p>Niste sigurni je li microblading za vas? Dođite prvo na razgovor.</p><a class="more-link" href="/rezerviraj">Rezervirajte</a></div>
        </div>
      </div>
    </section>

    <section class="sec on-black">
      <div class="wrap">
        <span class="label">Tretman korak po korak</span>
        <h2>Bez žurbe i <em>bez iznenađenja</em></h2>
        <div class="cards c4">
{steps_cards()}
        </div>
        <p style="margin-top:26px"><a class="more-link" href="/microblading">Detaljno o tretmanu</a></p>
      </div>
    </section>


    <section class="sec sand" id="radovi-najava">
      <div class="wrap">
        <span class="label">Radovi</span>
        <h2>Obrve <em>mojih klijentica</em></h2>
        <div class="fresh2 fresh3">
          <figure><a href="/radovi"><img src="/assets/radovi/svjeze_obrve_1.jpg" alt="Obrve odmah nakon microbladinga" width="1600" height="900" loading="lazy"></a></figure>
          <figure><a href="/radovi"><img src="/assets/radovi/k2_3_poslije.jpg" alt="Obrve odmah nakon microbladinga, druga klijentica" width="1600" height="900" loading="lazy"></a></figure>
          <figure><a href="/radovi"><img src="/assets/radovi/k3_poslije.jpg" alt="Obrve nakon microbladinga, treća klijentica" width="1280" height="718" loading="lazy"></a></figure>
        </div>
        <p><a class="more-link" href="/radovi">Svi radovi, prije i poslije</a></p>
      </div>
    </section>

    <section class="sec white">
      <div class="wrap split">
        <div>
          <span class="label">Njega</span>
          <h2>Prvih deset dana <em>je najvažnije</em></h2>
          <p class="intro">Koliko će obrve trajati i kako će izgledati ovisi i o njezi kod kuće. Nakon tretmana dobivate upute, a ovdje ih uvijek možete ponovno pročitati.</p>
          <a class="more-link" href="/njega">Upute za njegu</a>
        </div>
        <ul class="ticks">
          <li>Obrve držite suhima i ne dirajte ih.</li>
          <li>Bez šminke, saune, bazena i sunčanja na obrvama.</li>
          <li>Krustice ne skidajte, same otpadnu.</li>
          <li>Boja se smiri tek nakon nekoliko tjedana.</li>
        </ul>
      </div>
    </section>

    <section class="sec on-black">
      <div class="wrap split">
        <div>
          <span class="label">Kontakt</span>
          <h2>Gdje <em>me možete naći</em></h2>
          <p class="intro">Pobijenih franjevaca 8a, Široki Brijeg.</p>
          <p>Zgrada Parts tehničkog pregleda, drugi kat.</p>
          <a class="more-link" href="/kontakt">Karta i upute</a>
        </div>
        <div>
          <h3>Radno vrijeme</h3>
          <table class="hours" id="hours"></table>
        </div>
      </div>
    </section>

{cta("Spremni za <em>nove obrve?</em>", "Odaberite termin online. Ako niste sigurni, rezervirajte konzultacije i porazgovarat ćemo.")}"""

PHIBROWS = f"""{page_hero("Microblading", "Tretman", "Microblading <em>dlaka po dlaka</em>", "Tehnika ručnog iscrtavanja dlačica i mjerenje oblika prema zlatnom rezu. Ovdje je sve što trebate znati prije prvog termina.")}

    <section class="sec">
      <div class="wrap split">
        <div>
          <span class="label">Što je</span>
          <h2>Dlačice koje <em>izgledaju kao prave</em></h2>
          <p class="intro">Kod microbladinga se ručnim alatom s finim iglicama crtaju tanke linije u smjeru rasta dlačica, a pigment se unosi u površinski sloj kože. Nije klasična tetovaža: ide pliće i s vremenom blijedi.</p>
          <p>Iva je certificirana PhiBrows Artist i radi samo s alatima i pigmentima koji su za to odobreni.</p>
        </div>
        <div>
          <span class="label">Zlatni rez</span>
          <h2>Oblik prema <em>vašem licu</em></h2>
          <p>Prije crtanja se mjere udaljenosti na licu i iz njih određuju početak, najviša točka i kraj obrve, u omjeru zlatnog reza (otprilike 1 : 1,618). Zato oblik nije šablona: svako lice dobije svoj.</p>
          <p>Crtež olovkom vidite i odobravate prije nego što počnemo.</p>
        </div>
      </div>
    </section>

{photo_split("/assets/radovi/k2_2_crtez.jpg", "Nacrtan oblik obrva prije iscrtavanja dlačica", "Prvo crtež", "Oblik vidite <em>prije prve dlačice</em>", "Obrve prvo izmjerim i nacrtam olovkom. Dlačice počinjem raditi tek kad ste zadovoljni oblikom i kad ga vidite u ogledalu.", ("/radovi", "Pogledajte radove"))}    <section class="sec on-black">
      <div class="wrap">
        <span class="label">Tijek tretmana</span>
        <h2>Četiri <em>koraka</em></h2>
        <div class="cards c4">
{steps_cards()}
        </div>
      </div>
    </section>

{photo_band("/assets/radovi/svjeze_obrve_2.jpg", "Obrve izbliza odmah nakon microbladinga", "Dlačice izbliza, odmah nakon tretmana")}    <section class="sec white">
      <div class="wrap split">
        <div>
          <span class="label">Kome odgovara</span>
          <h2>Za koga je <em>microblading</em></h2>
          <ul class="ticks">
            <li>Za rijetke, svijetle ili neujednačene obrve.</li>
            <li>Za one koje svaki dan crtaju obrve olovkom.</li>
            <li>Za obrve koje su s vremenom prorijeđene.</li>
            <li>Za one koje žele prirodan izgled, bez efekta tetovaže.</li>
          </ul>
        </div>
        <div>
          <span class="label">Kad tretman nije moguć</span>
          <h2>Kad se <em>čeka ili ne radi</em></h2>
          <p>Uobičajeno se tretman ne radi ili odgađa u trudnoći i tijekom dojenja, uz lijekove za razrjeđivanje krvi, kod upala, herpesa ili kožnih bolesti na području obrva, kod sklonosti keloidima te tijekom i nakon nekih terapija (npr. izotretinoin, kemoterapija).</p>
          <p class="note">Ovo nije potpun popis. Na konzultacijama prolazimo vaše zdravstveno stanje i Iva vam kaže što vrijedi za vas.</p>
        </div>
      </div>
    </section>

    <section class="sec">
      <div class="wrap">
        <span class="label">Česta pitanja</span>
        <h2>Pitanja <em>prije prvog termina</em></h2>
        <div class="faq">
{faq([
    ("Boli li?", "Prije i tijekom tretmana koristi se anestetik, pa većina klijentica osjeća samo blago grebanje. Osjetljivost se razlikuje od osobe do osobe."),
    ("Koliko traje tretman?", "Prvi tretman s konzultacijama, mjerenjem i crtežom traje oko dva i pol sata. Korekcija je kraća."),
    ("Koliko dugo traje rezultat?", "Najčešće godinu do dvije, ovisno o tipu kože, njezi, suncu i načinu života. Masnija koža obično brže izbacuje pigment."),
    ("Zašto je potrebna korekcija?", "Koža ne primi pigment svugdje jednako. Na korekciji se popune dlačice koje su izblijedjele i doradi boja. Termin se dogovara nakon što koža zacijeli, obično za mjesec do mjesec i pol."),
    ("Mogu li odmah na posao?", "Možete. Prvih dana obrve su tamnije i izraženije, ali izgled nije neugodan za svakodnevne obveze."),
    ("Što ako imam stari permanent na obrvama?", "Ovisi o tome koliko je izblijedio. Pošaljite fotografiju ili dođite na konzultacije pa ćemo vidjeti je li moguće raditi preko njega."),
])}
        </div>
      </div>
    </section>

{cta("Najbolji početak su <em>konzultacije</em>", "Porazgovarat ćemo o obliku, boji i vašoj koži, bez obveze.", secondary=("/usluge", "Usluge i cijene"))}"""

USLUGE = f"""{page_hero("Usluge", "Usluge i cijene", "Usluge <em>i cijene</em>", "Prvi tretman, korekcija i osvježenje. Cijene i trajanje termina su u cjeniku, a termin rezervirate online.")}

    <section class="sec white" id="usluge">
      <div class="wrap">
        <span class="label">Cjenik</span>
        <h2>Cijene</h2>
        <div class="price-list" id="price-list"><p class="empty">Učitavanje…</p></div>
        <p class="note" style="margin-top:18px">Cijene su u konvertibilnim markama (KM).</p>
      </div>
    </section>

{photo_band("/assets/radovi/k2_3_poslije.jpg", "Obrve odmah nakon prvog tretmana", "Prvi tretman, odmah poslije", pos="50% 45%")}    <section class="sec">
      <div class="wrap">
        <span class="label">Što dobivate</span>
        <h2>Što je <em>uključeno</em></h2>
        <div class="cards">
          <div class="card"><span class="num">1</span><h3>Microblading</h3><p>Konzultacije, mjerenje prema zlatnom rezu, crtež olovkom, anestetik, iscrtavanje dlačica i upute za njegu.</p></div>
          <div class="card"><span class="num">2</span><h3>Korekcija</h3><p>Dorada dlačica i boje nakon što koža zacijeli. Termin dogovaramo kad su obrve smirene, obično za mjesec do mjesec i pol.</p></div>
          <div class="card"><span class="num">3</span><h3>Osvježenje</h3><p>Kad pigment izblijedi, osvježimo boju i dlačice. Koliko često, ovisi o koži i njezi.</p></div>
        </div>
      </div>
    </section>

    <section class="sec on-black">
      <div class="wrap split">
        <div>
          <span class="label">Priprema</span>
          <h2>Prije <em>termina</em></h2>
          <p class="intro">Nekoliko stvari koje pomažu da koža bolje primi pigment.</p>
          <a class="more-link" href="/njega">Sve upute za njegu</a>
        </div>
        <ul class="ticks">
          <li>Dan prije bez alkohola, a na dan tretmana bez puno kave.</li>
          <li>Ako nemate preporuku liječnika, nekoliko dana prije izbjegavajte aspirin i ibuprofen.</li>
          <li>Tjedan prije bez bojanja, depilacije i pilinga obrva.</li>
          <li>Ne dolazite izgorjeli od sunca.</li>
        </ul>
      </div>
    </section>

    <section class="sec">
      <div class="wrap">
        <span class="label">Česta pitanja</span>
        <h2>O terminima <em>i plaćanju</em></h2>
        <div class="faq">
{faq([
    ("Kako rezerviram termin?", "Na stranici Rezerviraj odaberete uslugu, dan i vrijeme te upišete svoje podatke. Potvrdu dobivate emailom."),
    ("Mogu li otkazati ili pomaknuti termin?", "Možete, preko linka u emailu s potvrdom. Pravilo o otkazivanju piše u koraku s podacima prije slanja rezervacije."),
    ("Je li korekcija uključena u cijenu?", "U cjeniku iznad svaka usluga ima svoju cijenu. Ako vas zanima nešto više, pitajte na konzultacijama."),
])}
        </div>
      </div>
    </section>

{cta("Odaberite <em>svoj termin</em>", "Slobodni termini vide se odmah, bez poziva i poruka.", secondary=("/microblading", "O tretmanu"))}"""

NJEGA = f"""{page_hero("Njega", "Njega", "Njega <em>nakon tretmana</em>", "Kako se pripremiti i kako paziti na obrve dok koža zacjeljuje. Iva vam upute daje i na terminu, ovdje ih imate uvijek pri ruci.")}

    <section class="sec">
      <div class="wrap split">
        <div>
          <span class="label">Prije</span>
          <h2>Prije <em>tretmana</em></h2>
          <ul class="ticks">
            <li>24 sata prije bez alkohola, a na dan tretmana bez puno kave.</li>
            <li>Ako nemate preporuku liječnika, nekoliko dana prije bez aspirina i ibuprofena.</li>
            <li>Tjedan prije bez bojanja, depilacije, čupanja i pilinga obrva.</li>
            <li>Dva tjedna prije bez retinola i kiselina na području obrva.</li>
            <li>Bez sunčanja i solarija neposredno prije.</li>
          </ul>
        </div>
        <div>
          <span class="label">Važno</span>
          <h2>Javite se <em>na vrijeme</em></h2>
          <p class="intro">Ako ste trudni, dojite, uzimate lijekove ili imate neku kožnu promjenu na obrvama, recite to prije termina.</p>
          <p class="note">Ove upute su općenite. Iva će vam na konzultacijama reći što vrijedi za vas.</p>
        </div>
      </div>
    </section>

    <section class="sec white">
      <div class="wrap">
        <span class="label">Zacjeljivanje</span>
        <h2>Što očekivati <em>dan po dan</em></h2>
        <div class="timeline">
          <div><b>Dan 1 do 3</b><p>Obrve su tamnije i izraženije nego što će biti. Koža može biti blago crvena. Obrve nježno brišite kako upute kažu i ne dirajte ih prstima.</p></div>
          <div><b>Dan 4 do 10</b><p>Pojavljuju se tanke krustice i ljuštenje, a obrve mogu svrbjeti. Ne češite i ne skidajte krustice, jer s njima ide i pigment.</p></div>
          <div><b>Dan 10 do 14</b><p>Nakon ljuštenja obrve izgledaju svjetlije, ponekad kao da je pigment nestao. To je normalno.</p></div>
          <div><b>Tjedan 3 do 6</b><p>Boja se vraća i smiruje. Tada se vidi pravi rezultat i dogovara korekcija.</p></div>
        </div>
      </div>
    </section>

{photo_split("/assets/radovi/svjeze_obrve_1.jpg", "Svježe obrve nekoliko minuta nakon tretmana", "Prvi dani", "Odmah nakon tretmana <em>obrve su tamnije</em>", "Ovako obrve izgledaju odmah nakon tretmana. Kroz desetak dana boja se smiri i dlačice postanu mekše, a pravi rezultat vidi se na korekciji.", cls="sec")}    <section class="sec on-black">
      <div class="wrap split">
        <div>
          <span class="label">Prvih 10 dana</span>
          <h2>Izbjegavajte</h2>
          <ul class="ticks no">
            <li>Vodu i šminku na obrvama.</li>
            <li>Saunu, bazen, more i jako znojenje.</li>
            <li>Sunce i solarij.</li>
            <li>Spavanje na licu, ako možete.</li>
            <li>Češanje i skidanje krustica.</li>
          </ul>
        </div>
        <div>
          <span class="label">Dugoročno</span>
          <h2>Da obrve <em>traju duže</em></h2>
          <ul class="ticks">
            <li>Na suncu zaštitite obrve kremom sa zaštitnim faktorom.</li>
            <li>Pilinge, retinol i kiseline ne nanosite na obrve.</li>
            <li>Prije laserskih i estetskih tretmana lica recite da imate microblading.</li>
            <li>Na osvježenje dođite kad boja izblijedi.</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="sec">
      <div class="wrap">
        <span class="label">Kad se javiti</span>
        <h2>Nešto vam <em>nije jasno?</em></h2>
        <p class="intro">Ako crvenilo i oteklina ne prolaze nakon nekoliko dana, ako se pojavi gnoj ili jaka bol, javite se Ivi, a po potrebi i liječniku. Za sva druga pitanja tijekom zacjeljivanja slobodno se javite.</p>
        <a class="more-link" href="/kontakt">Kontakt</a>
      </div>
    </section>

{cta("Vrijeme je <em>za korekciju?</em>", "Korekciju rezervirate online, kad obrve zacijele.", secondary=("/usluge", "Usluge i cijene"))}"""

O_MENI = f"""{page_hero("O meni", "O meni", "Iva Šaravanja", "PhiBrows Artist iz Širokog Brijega.")}

    <section class="sec">
      <div class="wrap split">
        <div class="photo" id="about-photo"></div>
        <div>
          <span class="label">Moja priča</span>
          <h2>Obrve koje <em>pristaju licu</em></h2>
          <p class="intro">Bavim se microbladingom. Naziv PhiBrows Artist nosim od 4. 12. 2026.</p>
          <p>Jedina sam PhiBrows Artist u Širokom Brijegu. Salon je u Ulici pobijenih franjevaca 8a, na drugom katu zgrade Parts tehničkog pregleda, a termine je najlakše rezervirati online.</p>
        </div>
      </div>
    </section>

    <section class="sec on-black">
      <div class="wrap split rev">
        <div>
          <span class="label">Certifikat</span>
          <h2>PhiBrows <em>Artist</em></h2>
          <p class="intro">Naziv se dobiva nakon završene edukacije. Radim samo s odobrenim alatima i pigmentima.</p>
        </div>
        <figure class="figure"><img src="/assets/photos/certifikat.jpg" alt="Certifikat PhiBrows Artist, Iva Šaravanja, 4. 12. 2026." width="1200" height="855" loading="lazy"></figure>
      </div>
    </section>

    <section class="sec white">
      <div class="wrap split">
        <a class="karta-fig" href="https://cert.phi-academy.com/map?member=f774e997-33af-454e-ac00-ba7906e629e3" target="_blank" rel="noopener" aria-label="Otvori Ivin profil na službenoj karti"><img src="/assets/photos/phi_karta_profil.jpg" alt="Profil na službenoj karti: Iva Šaravanja, PhiBrows Artist, Široki Brijeg" width="780" height="1688" loading="lazy"></a>
        <div>
          <span class="label">Službena karta</span>
          <h2>Provjerite <em>sami</em></h2>
          <p class="intro">Svaki PhiBrows Artist upisan je na službenu kartu akademije. Tamo me možete pronaći pod Bosna i Hercegovina, Široki Brijeg.</p>
          <p>Kliknite na sliku ili na poveznicu ispod i otvorit će se moj profil na službenoj karti. U Širokom Brijegu je jedna oznaka, i to sam ja.</p>
          <a class="more-link" href="https://cert.phi-academy.com/map?member=f774e997-33af-454e-ac00-ba7906e629e3" target="_blank" rel="noopener">Otvorite moj profil na karti</a>
        </div>
      </div>
    </section>

    <section class="sec">
      <div class="wrap split">
        <div>
          <span class="label">S edukacije</span>
          <h2>Prvi rad, <em>dlaka po dlaka</em></h2>
          <p class="intro">Ovako je izgledao moj prvi rad na edukaciji, uz mentoricu koja prati svaki potez.</p>
          <a class="more-link" href="/radovi">Pogledajte prije i poslije</a>
        </div>
        <figure class="video-fig"><video src="/assets/video/edukacija.mp4" poster="/assets/video/edukacija_poster.jpg" width="320" height="568" autoplay muted loop playsinline preload="metadata" aria-label="Iva radi microblading na edukaciji"></video></figure>
      </div>
    </section>

    <section class="sec white">
      <div class="wrap">
        <span class="label">Kako radim</span>
        <h2>Što mi je <em>važno</em></h2>
        <div class="cards">
          <div class="card"><h3>Prirodan izgled</h3><p>Dlačice prate smjer i boju vaših obrva, da se ne vidi da su crtane.</p></div>
          <div class="card"><h3>Mjerenje, ne šablona</h3><p>Oblik se određuje prema proporcijama vašeg lica i odobravate ga prije početka.</p></div>
          <div class="card"><h3>Iskreno na konzultacijama</h3><p>Ako tretman nije za vas ili treba pričekati, reći ću vam to.</p></div>
        </div>
      </div>
    </section>

{cta("Upoznajmo se <em>na konzultacijama</em>", "Pogledat ćemo vaše obrve i dogovoriti oblik i boju.", secondary=("/radovi", "Pogledajte radove"))}"""

RADOVI = f"""{page_hero("Radovi", "Radovi", "Moji <em>radovi</em>", "Obrve klijentica nakon microbladinga. Novi radovi dolaze na vrh.")}

    <section class="sec">
      <div class="wrap">
        <span class="label">Najnoviji rad</span>
        <h2>Svježe <em>obrve</em></h2>
        <p class="intro">Obrve odmah nakon tretmana. Dlačice su crtane jedna po jedna, u smjeru u kojem rastu prirodne obrve.</p>
        <div class="fresh2">
          <figure><a href="/assets/radovi/svjeze_obrve_1.jpg" target="_blank" rel="noopener"><img src="/assets/radovi/svjeze_obrve_1.jpg" alt="Obrve odmah nakon microbladinga, obje obrve i oči" width="1600" height="900" loading="lazy"></a></figure>
          <figure><a href="/assets/radovi/svjeze_obrve_2.jpg" target="_blank" rel="noopener"><img src="/assets/radovi/svjeze_obrve_2.jpg" alt="Obrve izbliza, dlaka po dlaka" width="1600" height="900" loading="lazy"></a></figure>
        </div>
      </div>
    </section>

    <section class="sec white">
      <div class="wrap split">
        <div>
          <span class="label">Iz rada</span>
          <h2>Mjerenje, crtanje, <em>rezultat</em></h2>
          <p class="intro">Kratki isječci s edukacije: označen oblik prije iscrtavanja, rad dlaku po dlaku i obrve na kraju tretmana.</p>
          <a class="more-link" href="/microblading">Kako izgleda tretman</a>
        </div>
        <figure class="video-fig"><video src="/assets/video/iz_rada_2.mp4" poster="/assets/video/iz_rada_2_poster.jpg" width="352" height="624" autoplay muted loop playsinline preload="metadata" aria-label="Isječci iz rada: mjerenje, crtanje dlačica i gotove obrve"></video></figure>
      </div>
    </section>

    <section class="sec">
      <div class="wrap">
        <span class="label">S edukacije</span>
        <h2>Od crteža <em>do obrva</em></h2>
        <p class="intro">Svaki tretman ide istim redom: prvo gledamo vaše obrve, onda mjerim i crtam oblik, a dlačice radim tek kad oblik odobrite.</p>
        <div class="steps3">
          <figure><a href="/assets/radovi/k2_1_prije.jpg" target="_blank" rel="noopener"><img src="/assets/radovi/k2_1_prije.jpg" alt="Obrve prije tretmana" width="1600" height="900" loading="lazy"></a><figcaption><b>1</b> Prije</figcaption></figure>
          <figure><a href="/assets/radovi/k2_2_crtez.jpg" target="_blank" rel="noopener"><img src="/assets/radovi/k2_2_crtez.jpg" alt="Izmjeren i nacrtan oblik obrva" width="1600" height="900" loading="lazy"></a><figcaption><b>2</b> Mjerenje i crtež</figcaption></figure>
          <figure><a href="/assets/radovi/k2_3_poslije.jpg" target="_blank" rel="noopener"><img src="/assets/radovi/k2_3_poslije.jpg" alt="Obrve odmah nakon microbladinga" width="1600" height="900" loading="lazy"></a><figcaption><b>3</b> Odmah poslije</figcaption></figure>
        </div>
      </div>
    </section>

    <section class="sec" id="obrve">
      <div class="wrap">
        <span class="label">Prije i poslije</span>
        <h2>Prije <em>i poslije</em></h2>
        <div class="ba-list" id="ba-list"></div>
        <div class="more"><button type="button" class="btn btn-outline" data-more="obrve" hidden>Prikaži više</button></div>
      </div>
    </section>

    <section class="sec white" id="lookovi">
      <div class="wrap">
        <span class="label">Galerija</span>
        <h2>Gotove <em>obrve</em></h2>
        <div class="looks" id="looks"></div>
        <div class="more"><button type="button" class="btn btn-outline" data-more="lookovi" hidden>Više radova</button></div>
      </div>
    </section>

    <section class="sec on-black">
      <div class="wrap split">
        <div>
          <span class="label">Na fotografijama</span>
          <h2>Kako gledati <em>fotografije</em></h2>
          <p class="intro">Fotografije odmah nakon tretmana pokazuju tamnije obrve nego što će biti nakon zacjeljivanja. Zato je dobro gledati i fotografije zacijeljenih obrva.</p>
        </div>
        <ul class="ticks">
          <li>Svježe obrve su tamnije i oštrije.</li>
          <li>Nakon ljuštenja izgledaju svjetlije.</li>
          <li>Pravi rezultat se vidi nakon korekcije.</li>
        </ul>
      </div>
    </section>

{cta("Želite <em>ovakve obrve?</em>", "Rezervirajte konzultacije ili odmah prvi tretman.")}"""

KONTAKT = f"""{page_hero("Kontakt", "Kontakt", "Kontakt <em>i lokacija</em>", "Salon je u Širokom Brijegu, u Ulici pobijenih franjevaca 8a. Ovdje su karta, radno vrijeme i kontakt.")}

    <section class="sec">
      <div class="wrap split">
        <div>
          <span class="label">Adresa</span>
          <h2>Kako <em>do salona</em></h2>
          <p class="intro">Pobijenih franjevaca 8a, 88220 Široki Brijeg.</p>
          <p>Salon je na drugom katu zgrade u kojoj je Parts tehnički pregled. Gumb Upute do salona otvara navigaciju u Google ili Apple kartama.</p>
        </div>
        <div>
          <span class="label">Prije dolaska</span>
          <h2>Dobro <em>je znati</em></h2>
          <ul class="ticks">
            <li>Termin se rezervira unaprijed, online.</li>
            <li>Na microblading dođite bez šminke na obrvama.</li>
            <li>Ako kasnite ili ne možete doći, javite se na vrijeme.</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="sec contact-page" id="kontakt">
      <div class="wrap contact-grid">
        <div class="contact-head">
          <span class="label">Kontakt</span>
          <h2>Adresa i radno vrijeme</h2>
        </div>
        <ul class="contact-list" id="contact-list"></ul>
        <a class="map-wrap" id="map-link" data-route target="_blank" rel="noopener" aria-label="Otvori upute do salona u Google kartama">
          <iframe class="map" id="map" title="Lokacija salona na karti" referrerpolicy="no-referrer-when-downgrade" tabindex="-1"></iframe>
        </a>
        <div class="contact-hours">
          <h3>Radno vrijeme</h3>
          <table class="hours" id="hours"></table>
        </div>
        <a class="btn route-btn" id="route-btn" data-route target="_blank" rel="noopener">Upute do salona</a>
      </div>
    </section>

{photo_split("/assets/photos/iva.jpg", "Iva Šaravanja", "Vidimo se", "Dočekat ću vas <em>u salonu</em>", "Na prvom terminu imamo vremena za razgovor. Pogledat ćemo vaše obrve i zajedno dogovoriti oblik i boju.", ("/o-meni", "Više o meni"), w=864, h=1080, cls="sec", portrait=True)}    <section class="sec white">
      <div class="wrap">
        <span class="label">Pitanja</span>
        <h2>Prije nego <em>pišete</em></h2>
        <div class="faq">
{faq([
    ("Kako najbrže dobijem termin?", "Online, na stranici Rezerviraj. Tamo vidite sve slobodne termine."),
    ("Mogu li prvo samo pitati?", "Naravno. Možete rezervirati konzultacije ili se javiti porukom."),
    ("Radite li vikendom?", "Radno vrijeme je u tablici iznad. Slobodni termini su u rezervaciji."),
])}
        </div>
      </div>
    </section>

{cta("Rezervirajte <em>online</em>", "Odaberite uslugu i vrijeme koje vam odgovara.")}"""

REZERVIRAJ = f"""{page_hero("Rezerviraj", "Rezervacija", "Online rezervacija", "Odaberite uslugu, dan i vrijeme. Potvrdu dobivate emailom.")}

    <section class="sec white sp-booking" id="rezervacija">
      <div class="wrap">
        {WIDGET}
      </div>
    </section>

    <section class="sec">
      <div class="wrap cards">
        <div class="card"><span class="num">1</span><h3>Prvi put?</h3><p>Ako niste sigurni je li microblading za vas, odaberite konzultacije.</p><a class="more-link" href="/microblading">O tretmanu</a></div>
        <div class="card"><span class="num">2</span><h3>Priprema</h3><p>Dan prije bez alkohola, tjedan prije bez bojanja i depilacije obrva.</p><a class="more-link" href="/njega">Upute</a></div>
        <div class="card"><span class="num">3</span><h3>Korekcija</h3><p>Rezervirajte je kad obrve zacijele, obično za mjesec do mjesec i pol.</p><a class="more-link" href="/usluge">Usluge</a></div>
      </div>
    </section>

{photo_band("/assets/radovi/svjeze_obrve_1.jpg", "Obrve odmah nakon microbladinga", "Rezervirajte termin i dogovorimo oblik na konzultacijama", pos="50% 35%")}    <section class="sec on-black">
      <div class="wrap">
        <span class="label">Česta pitanja</span>
        <h2>O <em>rezervaciji</em></h2>
        <div class="faq">
{faq([
    ("Kad je termin potvrđen?", "Kad dobijete email s potvrdom."),
    ("Ne vidim slobodan termin koji mi treba.", "Ako je uključena lista čekanja, upišite se i javit ćemo vam kad se termin oslobodi."),
    ("Kako otkazati?", "Preko linka u emailu s potvrdom, u roku koji piše u pravilima otkazivanja."),
])}
        </div>
      </div>
    </section>"""

PAGES = [
    ("index", "so pure brows · Microblading · Široki Brijeg", "Microblading u Širokom Brijegu. Iva Šaravanja, PhiBrows Artist. Prirodne obrve dlaka po dlaka, rezervacija online.", "/", HOME),
    ("microblading", "Microblading · so pure brows", "Što je microblading, kako izgleda tretman, kome odgovara i česta pitanja.", "/microblading", PHIBROWS),
    ("usluge", "Usluge i cijene · so pure brows", "Microblading, korekcija, osvježenje i konzultacije: cijene, trajanje i priprema.", "/usluge", USLUGE),
    ("njega", "Njega nakon microbladinga · so pure brows", "Upute prije tretmana i njega obrva tijekom zacjeljivanja, dan po dan.", "/njega", NJEGA),
    ("o-meni", "O meni · Iva Šaravanja · so pure brows", "Iva Šaravanja, PhiBrows Artist iz Širokog Brijega.", "/o-meni", O_MENI),
    ("radovi", "Radovi · so pure brows", "Obrve klijentica nakon microbladinga, prije i poslije.", "/radovi", RADOVI),
    ("kontakt", "Kontakt i lokacija · so pure brows", "Adresa, karta, radno vrijeme i kontakt salona u Širokom Brijegu.", "/kontakt", KONTAKT),
    ("rezerviraj", "Rezervacija termina · so pure brows", "Rezervirajte termin za microblading online.", "/rezerviraj", REZERVIRAJ),
]

for slug, title, desc, active, body in PAGES:
    (PUBLIC / f"{slug}.html").write_text(page(slug, title, desc, active, body), encoding="utf-8")
    print("napisano", slug)
