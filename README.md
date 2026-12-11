# osbournebookkeeping.com

Source for the Osbourne Bookkeeping website and the Decimal Points blog.

- Pages: `index.html`, `pricing.html`, `about.html`, `faq.html`, `contact.html`, `blog.html`, `privacy.html`
- Shared look and menu: `css/site.css`, `js/site.js`
- Blog posts: article bodies live in `_src/posts/`; `tools/build.py` wraps them in the page template and rebuilds `blog.html` and `privacy.html`
  - Run: `python3 tools/build.py .`

## Publishing dashboard
- Go to https://osbournebookkeeping.com/admin and sign in with GitHub.
- New posts are saved to `_posts/` and the site rebuilds automatically (`netlify.toml`).
- Older posts are stored as HTML (`format: html`); edit their wording carefully or ask for help with layout changes.
