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
    window.addEventListener('popstate', () => this.handleRouteChange())
  }

  navigate(path) {
    if (path !== window.location.pathname) {
      history.pushState(null, '', path)
      this.handleRouteChange()
    }
  }

  async handleRouteChange() {
    const path = window.location.pathname
    const pageName = routes[path] || 'home'

    this.updateActiveNav(path)

    if (!this.pageModules[pageName]) {
      this.pageModules[pageName] = await import(`./pages/${pageName}.js`)
    }

    await this.pageModules[pageName].render()

    window.scrollTo(0, 0)
    this.currentRoute = path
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
