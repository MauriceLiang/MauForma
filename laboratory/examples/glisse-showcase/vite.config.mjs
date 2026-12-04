import {defineConfig} from 'vite';
import {fileURLToPath} from 'node:url';
const here=p=>fileURLToPath(new URL(p,import.meta.url));
export default defineConfig({
  resolve:{alias:{glisse:here('../../../resources/vendor/glisse/src/index.ts'),react:here('./node_modules/react'),'react-dom':here('./node_modules/react-dom')},dedupe:['react','react-dom']},
  esbuild:{jsx:'automatic'},
  server:{fs:{allow:[here('../../../')]}},
  build:{target:'es2022'}
});
