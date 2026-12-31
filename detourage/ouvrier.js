// Détourage des photos sur l'appareil, sans envoi. Outil : @imgly/background-removal 1.4.5 (licence AGPL-3.0, voir LICENCE.md)
import {removeBackground} from './detourage.js';
const publicPath=new URL('./',import.meta.url).href;
onmessage=async e=>{try{const b=await removeBackground(e.data,{publicPath,model:'small',output:{format:'image/png'},progress:(k,c,t)=>postMessage({k,c,t})});postMessage({b})}catch(x){postMessage({x:String(x&&x.message||x)})}};
