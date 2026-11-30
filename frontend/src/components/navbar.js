export function initNavbar() {
  const navLinks = [
    ['Home', '/'],
    ['How It Works', '/how-it-works'],
    ['About', '/about'],
    ['Benefits', '/benefits'],
    ['Safety & Trust', '/safety']
  ]

  const html = `
    <div class="top-bar">
      <div class="wrap">
        <span>FormSathi Government Schemes Assistance</span>
        <span>Information and guidance for citizens</span>
        <span>Help & Information</span>
      </div>
    </div>
    <header>
      <div class="wrap bar">
        <a class="brand" href="/" aria-label="FormSathi — Home">
          <span class="formsathi-logo" role="img" aria-label="FormSathi logo"></span><span class="brand-name">FormSathi</span>
          <span class="brand-sub">Government Schemes Assistant</span>
        </a>
        <nav id="topnav" aria-label="Main navigation">
          ${navLinks.map(([label, href]) => `<a href="${href}">${label}</a>`).join('')}
        </nav>
        <a class="nav-cta" href="/chat">Start Chat</a>
        <button id="menu" aria-controls="topnav" aria-expanded="false" aria-label="Toggle navigation">Menu</button>
      </div>
    </header>
  `

  document.getElementById('site-header').innerHTML = html

  const menu = document.getElementById('menu')
  const nav = document.getElementById('topnav')

  menu.onclick = () => {
    const open = nav.classList.toggle('open')
    menu.setAttribute('aria-expanded', String(open))
    menu.textContent = open ? 'Close' : 'Menu'
  }

  nav.addEventListener('click', (e) => {
    if (e.target.matches('a')) {
      nav.classList.remove('open')
      menu.setAttribute('aria-expanded', 'false')
      menu.textContent = 'Menu'
    }
  })
}
