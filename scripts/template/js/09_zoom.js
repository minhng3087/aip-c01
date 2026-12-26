// ---- Zoom viewer: click an image or diagram to open it; wheel / pinch / buttons to zoom, drag to pan ----
const zoom=document.getElementById('zoom'), pic=zoom.querySelector('.pic');
let zw=1, zh=1, zs=1, zx=0, zy=0, zfit=1;  // natural size, scale, position, scale that fits the screen
function zoomDraw(){
  // Resize instead of using a CSS scale so that diagrams stay sharp
  const w=zw*zs, h=zh*zs, W=zoom.clientWidth, H=zoom.clientHeight;
  zx = w<=W ? (W-w)/2 : Math.min(0,Math.max(W-w,zx));
  zy = h<=H ? (H-h)/2 : Math.min(0,Math.max(H-h,zy));
  pic.style.width=w+'px'; pic.style.height=h+'px'; pic.style.transform='translate('+zx+'px,'+zy+'px)';
  zoom.classList.toggle('in', zs>zfit*1.01);
}
function zoomTo(s,cx=zoom.clientWidth/2,cy=zoom.clientHeight/2){
  s=Math.min(zfit*8,Math.max(zfit,s));
  zx=cx-(cx-zx)*s/zs; zy=cy-(cy-zy)*s/zs; zs=s; zoomDraw();
}
function zoomFit(){ zfit=Math.min((zoom.clientWidth-24)/zw,(zoom.clientHeight-24)/zh,3); zs=zfit; zoomDraw(); }
function zoomOpen(el){
  const src = el.tagName==='IMG' ? el : el.querySelector('svg');
  if(!src) return;
  if(src===el){ zw=el.naturalWidth; zh=el.naturalHeight; }
  else { const v=src.viewBox.baseVal, r=src.getBoundingClientRect(); zw=v&&v.width||r.width; zh=v&&v.height||r.height; }
  if(!zw || !zh) return;
  const c=src.cloneNode(true); c.removeAttribute('tabindex'); c.removeAttribute('title');
  pic.replaceChildren(c); zoom.showModal(); zoomFit();
}
const docEl=document.getElementById('doc');
docEl.addEventListener('click',e=>{
  const el=e.target.closest('img,.mermaid');
  if(el && !e.target.closest('a') && !String(getSelection())) zoomOpen(el);
});
docEl.addEventListener('keydown',e=>{ if(e.key==='Enter' && e.target.matches('img,.mermaid')){ e.preventDefault(); zoomOpen(e.target); } });
zoom.addEventListener('close',()=>{ pic.replaceChildren(); pts.clear(); zoom.classList.remove('drag'); });
zoom.querySelector('.bar').addEventListener('click',e=>{
  const b=e.target.closest('button'); if(!b) return;
  ({in:()=>zoomTo(zs*1.5), out:()=>zoomTo(zs/1.5), fit:zoomFit, close:()=>zoom.close()})[b.dataset.z]();
});
zoom.addEventListener('wheel',e=>{ e.preventDefault(); zoomTo(zs*Math.exp(-e.deltaY*(e.deltaMode?0.05:0.0015)),e.clientX,e.clientY); },{passive:false});
const pts=new Map(); let moved=false, onPic=false;
zoom.addEventListener('pointerdown',e=>{
  if(e.button || e.target.closest('.bar')) return;
  if(!pts.size){ moved=false; onPic=!!e.target.closest('.pic'); } else moved=true;
  pts.set(e.pointerId,{x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY}); zoom.setPointerCapture(e.pointerId);
});
zoom.addEventListener('pointermove',e=>{
  const p=pts.get(e.pointerId); if(!p) return;
  if(!moved && Math.hypot(e.clientX-p.x0,e.clientY-p.y0)<6) return;
  moved=true; zoom.classList.add('drag');
  const o=[...pts].find(([id])=>id!==e.pointerId);
  if(o){  // pinch: keep the midpoint fixed
    const q=o[1], d0=Math.hypot(p.x-q.x,p.y-q.y), d1=Math.hypot(e.clientX-q.x,e.clientY-q.y);
    zx+=(e.clientX-p.x)/2; zy+=(e.clientY-p.y)/2;
    if(d0) zoomTo(zs*d1/d0,(e.clientX+q.x)/2,(e.clientY+q.y)/2);
  } else { zx+=e.clientX-p.x; zy+=e.clientY-p.y; zoomDraw(); }
  p.x=e.clientX; p.y=e.clientY;
});
zoom.addEventListener('pointerup',e=>{
  if(!pts.delete(e.pointerId) || pts.size) return;
  zoom.classList.remove('drag');
  if(moved) return;
  if(!onPic) zoom.close(); else if(zs>zfit*1.01) zoomFit(); else zoomTo(zfit*2.5,e.clientX,e.clientY);
});
zoom.addEventListener('pointercancel',e=>{ pts.delete(e.pointerId); zoom.classList.remove('drag'); });
window.addEventListener('resize',()=>{ if(zoom.open) zoomFit(); });
