import './style.css'
import './atmosphere.css'
import { Router } from './router.js'
import { initNavbar } from './components/navbar.js'
import { initFooter } from './components/footer.js'

initNavbar()
initFooter()

const router = new Router()

document.addEventListener('click', (e) => {
  const link = e.target.closest('a[href^="/"]')
  if (link && !link.hasAttribute('target') && !e.metaKey && !e.ctrlKey) {
    e.preventDefault()
    router.navigate(link.getAttribute('href'))
  }
})

router.init()
