// test-harness only: free decoded ImageBitmaps after GPU upload (no pixel change) to avoid OOM in swiftshader
(()=>{for (const C of [window.WebGL2RenderingContext, window.WebGLRenderingContext]) { if(!C) continue;
 for (const fn of ['texImage2D','texSubImage2D']) { const o=C.prototype[fn]; C.prototype[fn]=function(...a){ const r=o.apply(this,a); const im=a[a.length-1]; if (typeof ImageBitmap!=='undefined' && im instanceof ImageBitmap && im.width>=1024) { try{ setTimeout(()=>im.close(),0);}catch(e){} } return r; }; } }})();
