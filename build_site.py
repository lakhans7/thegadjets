#!/usr/bin/env python3
"""Build site/index.html from site/products.json + site/config.json.

Amazon links, in priority order for each product:
  1. "link" in products.json (e.g. an amzn.to short link from SiteStripe)
  2. "asin" in products.json  -> https://www.amazon.in/dp/<ASIN>/?tag=<amazon_tag>
  3. otherwise an Amazon.in search for the product name (+ tag if set)

  python3 site/build_site.py
"""
import html
import re
import json
import urllib.parse
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
products = json.loads((HERE / "products.json").read_text())
config = json.loads((HERE / "config.json").read_text())
TAG = config.get("amazon_tag", "").strip()
e = html.escape


def amazon_link(p):
    if p.get("link"):
        return p["link"]
    if p.get("asin"):
        url = f"https://www.amazon.in/dp/{p['asin']}/"
        return url + (f"?tag={urllib.parse.quote(TAG)}" if TAG else "")
    q = {"k": p["name"]}
    if TAG:
        q["tag"] = TAG
    return "https://www.amazon.in/s?" + urllib.parse.urlencode(q)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


groups = OrderedDict()
for p in products:
    groups.setdefault(p["category"], []).append(p)

chips = "\n".join(
    f'<a class="chip" href="#{slug(c)}">{e(c)} <span>{len(ps)}</span></a>' for c, ps in groups.items()
)

sections = []
for cat, ps in groups.items():
    cards = []
    for p in ps:
        cards.append(f"""
      <article class="card" id="p{p['id']}">
        <img src="img/p{p['id']}.jpg" alt="{e(p['name'])}" loading="lazy" width="600" height="750">
        <div class="body">
          <h3>{e(p['name'])}</h3>
          <p>{e(p['desc'])}</p>
          <p class="for"><strong>Good for:</strong> {e(p['good_for'])}</p>
          <a class="buy" href="{e(amazon_link(p))}" target="_blank" rel="sponsored nofollow noopener">Check price on Amazon</a>
        </div>
      </article>""")
    sections.append(f"""
  <section class="cat" id="{slug(cat)}">
    <h2>{e(cat)}</h2>
    <div class="grid">{''.join(cards)}
    </div>
  </section>""")

ig = config["instagram"]
_email = config.get("contact_email", "").strip()
contact = (f'Contact: <a href="mailto:{e(_email)}">{e(_email)}</a>' if _email
           else f'Contact: send us a DM on Instagram, <a href="https://www.instagram.com/{e(ig)}/" target="_blank" rel="noopener">@{e(ig)}</a>.')
page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(config['site_name'])} | {e(config['tagline'])}</title>
<meta name="description" content="{e(config['description'])}">
<meta property="og:title" content="{e(config['site_name'])}">
<meta property="og:description" content="{e(config['description'])}">
<meta property="og:image" content="img/p{products[0]['id']}.jpg">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='14' fill='%23ff6a2b'/><text x='32' y='43' font-size='32' font-family='Arial' font-weight='bold' text-anchor='middle' fill='white'>G</text></svg>">
<style>
  :root {{ --ink:#16181d; --muted:#5d6470; --line:#e7e3dc; --bg:#fbf8f3; --card:#fff; --accent:#ff6a2b; --accent-ink:#c2410c; }}
  * {{ box-sizing:border-box; }}
  html {{ scroll-behavior:smooth; }}
  body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Noto Sans",sans-serif; color:var(--ink); background:var(--bg); line-height:1.55; }}
  a {{ color:var(--accent-ink); }}
  .wrap {{ max-width:1160px; margin:0 auto; padding:0 20px; }}
  header {{ position:sticky; top:0; z-index:10; background:rgba(251,248,243,.92); backdrop-filter:blur(8px); border-bottom:1px solid var(--line); }}
  header .wrap {{ display:flex; align-items:center; justify-content:space-between; height:60px; }}
  .logo {{ font-weight:800; font-size:20px; letter-spacing:-.02em; color:var(--ink); text-decoration:none; }}
  .logo b {{ color:var(--accent); }}
  header nav a {{ margin-left:18px; color:var(--muted); text-decoration:none; font-size:14px; }}
  header nav a:hover {{ color:var(--ink); }}
  .hero {{ padding:56px 0 28px; }}
  .hero h1 {{ font-size:clamp(30px,5vw,48px); line-height:1.1; letter-spacing:-.03em; margin:0 0 14px; max-width:16em; }}
  .hero p {{ font-size:18px; color:var(--muted); max-width:38em; margin:0 0 22px; }}
  .disclosure {{ font-size:13px; color:var(--muted); background:#fff; border:1px solid var(--line); border-radius:10px; padding:10px 14px; display:inline-block; }}
  .chips {{ display:flex; flex-wrap:wrap; gap:8px; margin:26px 0 8px; }}
  .chip {{ text-decoration:none; color:var(--ink); background:#fff; border:1px solid var(--line); border-radius:999px; padding:7px 14px; font-size:14px; }}
  .chip span {{ color:var(--muted); margin-left:4px; }}
  .chip:hover {{ border-color:var(--accent); }}
  .cat {{ padding:28px 0 12px; scroll-margin-top:70px; }}
  .cat h2 {{ font-size:24px; letter-spacing:-.02em; margin:0 0 16px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:18px; }}
  @media (max-width:600px) {{ .grid {{ grid-template-columns:1fr 1fr; gap:10px; }} .card .body {{ padding:10px 10px 12px; }} .card h3 {{ font-size:15px; }} .card p {{ font-size:13px; }} .card .for {{ display:none; }} .buy {{ font-size:13px; padding:9px 6px; }} .hero {{ padding:32px 0 16px; }} .hero p {{ font-size:16px; }} header nav a {{ margin-left:12px; }} }}
  .card {{ background:var(--card); border:1px solid var(--line); border-radius:14px; overflow:hidden; display:flex; flex-direction:column; }}
  .card img {{ width:100%; height:auto; aspect-ratio:1/1; object-fit:cover; object-position:center 40%; display:block; background:#eee; }}
  .card .body {{ padding:14px 16px 16px; display:flex; flex-direction:column; flex:1; }}
  .card h3 {{ font-size:17px; margin:0 0 6px; letter-spacing:-.01em; }}
  .card p {{ margin:0 0 8px; font-size:14.5px; color:#33373f; }}
  .card .for {{ font-size:13.5px; color:var(--muted); }}
  .buy {{ margin-top:auto; display:block; text-align:center; background:var(--accent); color:#fff; text-decoration:none; font-weight:600; border-radius:10px; padding:11px 12px; }}
  .buy:hover {{ background:var(--accent-ink); }}
  .info {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:18px; padding:40px 0; }}
  .info div {{ background:#fff; border:1px solid var(--line); border-radius:14px; padding:20px; }}
  .info h2 {{ font-size:18px; margin:0 0 8px; }}
  .info p {{ margin:0 0 8px; font-size:14.5px; color:#33373f; }}
  .card:target {{ outline:3px solid var(--accent); box-shadow:0 0 0 8px rgba(255,106,43,.18); }}
  .card {{ scroll-margin-top:76px; }}
  footer {{ border-top:1px solid var(--line); padding:24px 0 40px; font-size:13px; color:var(--muted); }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <a class="logo" href="#">The<b>Gadjets</b></a>
    <nav><a href="#products">Products</a><a href="#about">About</a><a href="https://www.instagram.com/{e(ig)}/" target="_blank" rel="noopener">Instagram</a></nav>
  </div>
</header>

<main class="wrap">
  <section class="hero">
    <h1>{e(config['headline'])}</h1>
    <p>{e(config['intro'])}</p>
    <div class="disclosure">{e(config['disclosure'])}</div>
    <div class="chips" id="products">
{chips}
    </div>
  </section>
{''.join(sections)}

  <section class="info" id="about">
    <div>
      <h2>About {e(config['site_name'])}</h2>
      <p>{e(config['about'])}</p>
      <p>Follow us on Instagram: <a href="https://www.instagram.com/{e(ig)}/" target="_blank" rel="noopener">@{e(ig)}</a></p>
    </div>
    <div>
      <h2>How we pick products</h2>
      <p>{e(config['how_we_pick'])}</p>
    </div>
    <div id="disclosure">
      <h2>Affiliate disclosure</h2>
      <p>{e(config['disclosure'])} Buttons on this page link to Amazon.in. If you buy through them, we may earn a small commission at no extra cost to you. Prices and availability are shown on Amazon and can change.</p>
    </div>
    <div id="privacy">
      <h2>Privacy</h2>
      <p>This site has no accounts, forms or tracking of its own. When you click through to Amazon, Amazon's own privacy notice and cookies apply.</p>
      <p>{contact}</p>
    </div>
  </section>
</main>

<footer>
  <div class="wrap">© {e(config['year'])} {e(config['site_name'])} · {e(config['disclosure'])}</div>
</footer>
</body>
</html>
"""
(HERE / "index.html").write_text(page)
print(f"Built {HERE / 'index.html'}: {len(products)} products, tag={'set' if TAG else 'NOT set'}")
