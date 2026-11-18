import {mkdir,copyFile} from 'node:fs/promises';
await mkdir('static/wayfinding/vendor',{recursive:true});
await copyFile('node_modules/three/build/three.module.js','static/wayfinding/vendor/three.module.js');
await copyFile('node_modules/three/build/three.core.js','static/wayfinding/vendor/three.core.js');
await copyFile('node_modules/@zxing/browser/umd/zxing-browser.min.js','static/wayfinding/vendor/zxing-browser.min.js');
await copyFile('node_modules/lottie-web/build/player/lottie_light.min.js','static/wayfinding/vendor/lottie.min.js');
