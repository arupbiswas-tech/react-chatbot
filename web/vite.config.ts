import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  test: {
    // Plain Node by default (fast). Tests that render hooks/components opt in with
    // a `// @vitest-environment jsdom` comment at the top of the file.
    environment: 'node',
    // Keep tests independent of the developer's .env.local
    env: { VITE_API_URL: 'http://api.test', VITE_USE_MOCK: 'false' },
  },
  server: {
    // Files on a Windows drive (/mnt/d) don't emit change events inside WSL,
    // so poll for changes to keep hot reload working.
    watch: { usePolling: true, interval: 300 },
  },
})
