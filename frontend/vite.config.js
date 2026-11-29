import { defineConfig } from 'vite'

export default defineConfig({
  build: {
    rollupOptions: {
      input: {
        index: 'index.html',
        'how-it-works': 'how-it-works.html',
        about: 'about.html',
        benefits: 'benefits.html',
        safety: 'safety.html',
        chat: 'chat.html',
        privacy: 'privacy.html'
      }
    }
  }
})