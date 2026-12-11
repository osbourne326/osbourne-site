// Osbourne Bookkeeping — shared header, footer and menu for every page
{
  const pages = [
    ['index.html', 'Home'],
    ['pricing.html', 'Tax Pricing'],
    ['about.html', 'About'],
    ['faq.html', 'FAQ'],
    ['blog.html', 'Decimal Points'],
    ['contact.html', 'Contact']
  ];
  const here = location.pathname.split('/').pop() || 'index.html';
  const links = pages.map(([href, label]) =>
    `<li><a href="${href}"${href === here ? ' aria-current="page"' : ''}>${label}</a></li>`).join('');

  document.getElementById('site-header').innerHTML = `
    <div class="announce">Now booking 2026 tax returns. First 20 clients to send documents by Feb. 28 save $20.<a href="pricing.html">Details →</a></div>
    <nav>
      <a href="index.html" class="nav-logo">Osbourne <span>Bookkeeping</span></a>
      <ul class="nav-links">${links}</ul>
      <button class="hamburger" id="hamburger" aria-label="Open menu">&#9776;</button>
    </nav>
    <div class="mobile-menu" id="mobile-menu">
      <button class="mobile-close" id="mobile-close" aria-label="Close menu">&#10005;</button>
      <ul>${links}</ul>
    </div>`;

  document.getElementById('site-footer').innerHTML = `
    <footer>
      <div class="footer-inner">
        <div class="footer-logo">Osbourne <span>Bookkeeping</span></div>
        <div class="footer-links">
          ${pages.slice(1).map(([h, l]) => `<a href="${h}">${l}</a>`).join('')}
          <a href="privacy.html">Privacy Policy</a>
        </div>
      </div>
      <div class="footer-copy">© 2026 Osbourne Bookkeeping · All rights reserved · South Florida</div>
    </footer>`;

  // Favicon for every page
  for (const rel of ['icon', 'apple-touch-icon']) {
    const l = document.createElement('link'); l.rel = rel; l.href = 'favicon-180.png'; document.head.appendChild(l);
  }
  const menu = document.getElementById('mobile-menu');
  document.getElementById('hamburger').addEventListener('click', () => menu.classList.add('open'));
  document.getElementById('mobile-close').addEventListener('click', () => menu.classList.remove('open'));
}
