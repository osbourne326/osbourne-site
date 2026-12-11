# osbournebookkeeping.com

Source for the Osbourne Bookkeeping website and the Decimal Points blog.

- Pages: `index.html`, `pricing.html`, `about.html`, `faq.html`, `contact.html`, `blog.html`, `privacy.html`
- Shared look and menu: `css/site.css`, `js/site.js`
- Blog posts: article bodies live in `_src/posts/`; `tools/build.py` wraps them in the page template and rebuilds `blog.html` and `privacy.html`
  - Run: `python3 tools/build.py .`
