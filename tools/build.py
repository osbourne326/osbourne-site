"""Build blog posts, the blog index and the privacy page for osbournebookkeeping.com.

Usage: python3 tools/build.py .
Reads every _posts/<slug>.md (YAML front matter + Markdown or HTML body, written by hand or by
the /admin publishing dashboard) and writes <slug>.html, blog.html and privacy.html.
Netlify runs this on every deploy (see netlify.toml).
"""
import datetime
import html
import pathlib
import re
import sys

import markdown
import yaml

SITE = pathlib.Path(sys.argv[1])
TAX, BK = "Tax Tips", "Bookkeeping"


def nice(d):
    if isinstance(d, str):
        d = datetime.date.fromisoformat(d[:10])
    if isinstance(d, datetime.datetime):
        d = d.date()
    return d, f"{d:%B} {d.day}, {d.year}"


def load_posts():
    posts = []
    for f in sorted((SITE / "_posts").glob("*.md")):
        raw = f.read_text()
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", raw, re.S)
        if not m:
            continue
        meta = yaml.safe_load(m.group(1)) or {}
        if meta.get("draft"):
            continue
        body = m.group(2)
        html_body = body if meta.get("format") == "html" else markdown.markdown(
            body, extensions=["extra", "sane_lists"])
        date, date_text = nice(meta["date"])
        updated = meta.get("updated")
        words = len(re.sub(r"<[^>]+>", " ", html_body).split())
        posts.append(dict(
            slug=f.stem, title=meta["title"], cat=meta.get("category", TAX), date=date,
            date_text=date_text, updated_text=(nice(updated)[1] if updated else ""),
            mins=max(2, round(words / 200)), excerpt=meta.get("excerpt", ""),
            cta=meta.get("cta", "tax"), related=meta.get("related") or [], body=html_body))
    posts.sort(key=lambda p: p["date"], reverse=True)
    by_slug = {p["slug"]: p for p in posts}
    for p in posts:  # fill in related posts automatically when none were chosen
        rel = [r for r in p["related"] if r in by_slug and r != p["slug"]]
        for q in posts:
            if len(rel) >= 2:
                break
            if q["slug"] != p["slug"] and q["slug"] not in rel and q["cat"] == p["cat"]:
                rel.append(q["slug"])
        p["related"] = rel[:2]
    return posts, by_slug


CTAS = {
    "tax": ('Want someone to handle your return? I prepare individual and self-employed returns '
            'for a flat fee you know up front.',
            '<a href="pricing.html" class="btn-primary">See Tax Pricing</a>'
            '<a href="contact.html" class="btn-outline">Get in Touch</a>'),
    "self": ('Self-employed and want your Schedule C done right? Self-employed returns start at $275.',
             '<a href="pricing.html" class="btn-primary">See Tax Pricing</a>'
             '<a href="contact.html#self" class="btn-outline">Get in Touch</a>'),
    "prior": ('Need a past-due return filed? I prepare prior-year returns, priced the same as current-year returns.',
              '<a href="contact.html#prior" class="btn-primary">Get Help With a Past-Due Return</a>'),
    "bk": ('Bookkeeping clients: I\'m currently at capacity. Join the waitlist to hear first when spots open, '
           'or start with a ready-made template.',
           '<a href="contact.html#waitlist" class="btn-primary">Join the Waitlist</a>'
           '<a href="https://balanceddecimals.etsy.com" target="_blank" rel="noopener noreferrer" class="btn-outline">Shop Templates</a>'),
}

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500'
         '&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">\n'
         '  <link rel="stylesheet" href="css/site.css">')


def page(title, description, body):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="color-scheme" content="light">
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}">
  {FONTS}
</head>
<body>
  <div id="site-header"></div>
{body}
  <div id="site-footer"></div>
  <script src="js/site.js"></script>
</body>
</html>
"""


def build_post(p):
    article = p["body"]
    text, buttons = CTAS.get(p["cta"], CTAS["tax"])
    related = "".join(
        f'<a href="{r}.html"><span>{BY_SLUG[r]["cat"]}</span>{html.escape(BY_SLUG[r]["title"])}</a>'
        for r in p["related"])
    body = f"""
  <div class="page-head">
    <div class="crumbs"><a href="index.html">Home</a> / <a href="blog.html">Decimal Points</a> / {p['cat']}</div>
    <span class="section-label">{p['cat']}</span>
    <h1>{html.escape(p['title'])}</h1>
    <div class="meta"><span>{p['date_text']}</span>{f"<span>Updated {p['updated_text']}</span>" if p['updated_text'] else ''}<span>{p['mins']} min read</span></div>
  </div>
  <div class="post-layout">
    <article class="post-content">
{article}
      <div class="post-cta"><p>{text}</p><div class="btn-group">{buttons}</div></div>
      <div class="related"><h3>You might also like</h3><div class="related-grid">{related}</div></div>
    </article>
    <aside class="sidebar">
      <div class="card"><h3>Work with Osbourne Bookkeeping</h3><p>Tax preparation for individuals and the self-employed, fully remote.</p><a href="pricing.html" class="btn-primary">See Tax Pricing</a></div>
      <div class="card"><h3>Bookkeeping Templates</h3><p>Tested templates and guides for freelancers and small business owners.</p><a href="https://balanceddecimals.etsy.com" target="_blank" rel="noopener noreferrer" class="btn-outline">Shop Balanced Decimals</a></div>
      <div class="card"><h3>More from Decimal Points</h3><p>All articles on taxes, bookkeeping and small business finance.</p><a href="blog.html" class="btn-outline">View All Posts</a></div>
    </aside>
  </div>"""
    (SITE / f"{p['slug']}.html").write_text(
        page(f"{p['title']} | Decimal Points — Osbourne Bookkeeping", p["excerpt"], body))


def build_index():
    cards = "\n".join(f"""      <article class="card post-card" data-cat="{'tax' if p['cat'] == TAX else 'bk'}">
        <div class="post-cat">{p['cat']}</div>
        <h2><a href="{p['slug']}.html">{html.escape(p['title'])}</a></h2>
        <p>{html.escape(p['excerpt'])}</p>
        <div class="meta card-cta"><span>{p['date_text']}</span><span>{p['mins']} min read</span></div>
      </article>""" for p in POSTS)
    body = f"""
  <div class="page-head">
    <span class="section-label">The Osbourne Bookkeeping blog</span>
    <h1>Decimal Points</h1>
    <p>Practical guidance on taxes, bookkeeping and managing your finances with confidence.</p>
  </div>
  <section>
    <div class="filter-bar">
      <button class="filter-btn active" data-filter="all">All Posts</button>
      <button class="filter-btn" data-filter="tax">Tax Tips</button>
      <button class="filter-btn" data-filter="bk">Bookkeeping</button>
    </div>
    <div class="post-list">
{cards}
    </div>
  </section>
  <script>
  {{
    const btns = document.querySelectorAll('.filter-btn');
    btns.forEach(b => b.addEventListener('click', () => {{
      btns.forEach(x => x.classList.toggle('active', x === b));
      document.querySelectorAll('.post-card').forEach(c => {{
        c.hidden = !(b.dataset.filter === 'all' || c.dataset.cat === b.dataset.filter);
      }});
    }}));
  }}
  </script>"""
    (SITE / "blog.html").write_text(
        page("Decimal Points | Osbourne Bookkeeping Blog",
             "Practical articles on taxes, bookkeeping and small business finance.", body))


def build_privacy():
    body = """
  <div class="page-head">
    <span class="section-label">Legal</span>
    <h1>Privacy Policy</h1>
    <span class="pill">Last updated: December 2026</span>
  </div>
  <section class="legal">
    <h2>1. Introduction</h2>
    <p>Osbourne Bookkeeping is committed to protecting your personal information. This Privacy Policy explains how I collect, use and safeguard the information you provide when you use this website or my tax preparation and bookkeeping services.</p>
    <h2>2. Information I Collect</h2>
    <p>I may collect your name, email address and message when you submit the contact form; financial documents, tax records, Social Security numbers, bank statements and other sensitive financial information you provide for services; and any other information you choose to share.</p>
    <h2>3. How I Use Your Information</h2>
    <p>Your information is used only to provide the services you request. I do not sell, rent, trade or share your personal or financial information with third parties except as required by law or as you explicitly authorize.</p>
    <h2>4. Document Security</h2>
    <p>Please don't send tax documents or Social Security numbers through the contact form or by regular email. Once we agree on your service, you'll receive a secure link for sending documents. Financial documents are stored securely and accessed only by me. Client files are kept for at least 7 years in line with IRS guidelines. You may request deletion at any time by emailing osbournebookkeeping@gmail.com, subject to legal retention requirements.</p>
    <h2>5. Cookies &amp; Website Data</h2>
    <p>This website does not use tracking cookies beyond what its hosting provider, Netlify, uses to operate the site. No third-party advertising or tracking scripts are currently used.</p>
    <h2>6. Third-Party Services</h2>
    <p>This website is hosted by Netlify, which also processes contact form submissions. A secure document-sharing service is used to collect client documents. These providers have their own privacy policies and are used only to deliver services to you.</p>
    <h2>7. Advertising</h2>
    <p>The Decimal Points blog may display advertisements from Google AdSense or similar networks in the future, and may include affiliate links. If and when ads or affiliate links are introduced, this policy will be updated and affiliate links will be clearly disclosed.</p>
    <h2>8. Your Rights</h2>
    <p>You have the right to access, correct or request deletion of your personal information at any time. Email osbournebookkeeping@gmail.com and I'll respond within 10 business days.</p>
  </section>"""
    (SITE / "privacy.html").write_text(
        page("Privacy Policy | Osbourne Bookkeeping",
             "How Osbourne Bookkeeping collects, uses and protects your information.", body))


POSTS, BY_SLUG = load_posts()
for p in POSTS:
    build_post(p)
build_index()
build_privacy()
print("built", len(POSTS), "posts + blog.html + privacy.html")
