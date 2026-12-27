import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Served at https://ffjconsultingllc.com/docs2/dailytasks/ behind the Docs2 sign-in. Run data is read from ./data/ next to the page.
export default defineConfig({
  base: '/docs2/dailytasks/',
  plugins: [react()],
  build: { outDir: 'dist', emptyOutDir: true },
})
