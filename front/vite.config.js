import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      // later change with hosted addres for flask
      '/api': 'http://127.0.0.1:5000',
    },
  },
})
