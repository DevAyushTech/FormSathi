import { defineConfig } from 'vite'

export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'https://formsathi-api.onrender.com',
        changeOrigin: true,
        secure: true
      }
    }
  },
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