import { defineConfig } from 'vite'

// Link previews need whole addresses: `npm run deploy:preview` says its own.
process.env.VITE_SITE ??= 'https://davidyen1124.github.io/portfolio/'
// Relative paths, so the same build runs at /portfolio/ on GitHub Pages and at the root of a preview host.
export default defineConfig({
  base: './',
  build: { target: 'es2022', assetsInlineLimit: 0, chunkSizeWarningLimit: 1500 },
  server: { host: '127.0.0.1' },
  preview: { host: '127.0.0.1' },
  // the physics engine is 3 MB of machine code: src/phys.ts fetches it as a file, where the package would import it like a script
  optimizeDeps: { exclude: ['@dimforge/rapier3d'] },
  plugins: [{ name: 'rapier-wasm', enforce: 'pre', transform: (code, id) => (/rapier3d\/rapier_wasm3d\.js/.test(id) ? code.replace(/^import .*$/gm, '').replace('__wbg_set_wasm(wasm);', '') : undefined) }],
})
