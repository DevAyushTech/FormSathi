export const routes = {
  '/': 'home',
  '/how-it-works': 'how-it-works',
  '/about': 'about',
  '/benefits': 'benefits',
  '/safety': 'safety',
  '/chat': 'chat',
  '/privacy': 'privacy'
}

export class Router {
  constructor() {
    this.currentRoute = null
    this.pageModules = {}
    this.routeRequest = 0
    window.addEventListener('popstate', () => this.handleRouteChange())
  }

  navigate(path) {
    const normalized = path.split('?')[0].replace(/\/$/, '') || '/'
    if (normalized !== window.location.pathname) {
      history.pushState(null, '', normalized)
    }
    this.handleRouteChange()
  }

  async handleRouteChange() {
    const requestId = ++this.routeRequest
    const path = window.location.pathname
    const pageName = routes[path] || 'home'
    const main = document.getElementById('main')
    const footer = document.getElementById('site-footer')

    // Prevent the footer from appearing first while a page module loads.
    main.classList.add('route-loading')
    footer.hidden = true
    main.innerHTML = ''

    this.updateActiveNav(path)

    try {
      if (!this.pageModules[pageName]) {
        this.pageModules[pageName] = await import(`./pages/${pageName}.js`)
      }
      if (requestId !== this.routeRequest) return
      await this.pageModules[pageName].render()
      if (requestId !== this.routeRequest) return

      // Chat is a full-screen app surface: do not show the marketing footer.
      footer.hidden = path === '/chat'
      main.classList.remove('route-loading')
      window.scrollTo({ top: 0, behavior: 'instant' })
      this.currentRoute = path
    } catch (error) {
      if (requestId !== this.routeRequest) return
      main.classList.remove('route-loading')
      footer.hidden = false
      main.innerHTML = '<section class="wrap section"><h1>Page could not be loaded</h1><p>Please refresh and try again.</p></section>'
      console.error('FormSathi route failed to load:', error)
    }
  }

  updateActiveNav(path) {
    document.querySelectorAll('#topnav a').forEach(a => {
      a.classList.toggle('active', a.getAttribute('href') === path)
    })
  }

  init() {
    this.handleRouteChange()
  }
}
