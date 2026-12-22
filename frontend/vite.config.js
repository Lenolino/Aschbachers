import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// So kann dieselbe API-Adresse im Entwicklungsmodus und im fertigen Paket stehen.
export default defineConfig({
  plugins: [vue()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    fs: { strict: true, allow: ['.'] },
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
})
