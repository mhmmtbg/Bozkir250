import {buildSync} from 'esbuild';import fs from 'fs';
const r=buildSync({entryPoints:['viewer.js'],bundle:true,minify:true,format:'iife',write:false,target:'es2020',define:{createImageBitmap:'undefined'},legalComments:'inline'});
const js=r.outputFiles[0].text.replace(/<\/script/gi,'<\\/script');
const h=fs.readFileSync('page.html','utf8').replace('/*GLB*/',()=>fs.readFileSync('model.glb').toString('base64')).replace('/*DASH*/',()=>fs.readFileSync('../../electronics/dashboard/firmware/sim/dash.wasm').toString('base64')).replace('/*TEX*/',()=>fs.readFileSync('tex.json','utf8')).replace('/*JS*/',()=>js);
fs.writeFileSync('dual_sport_250_viewer.html',h);console.log('HTML',(h.length/1e6).toFixed(2),'MB');
