function route(){
  if(zoom.open) zoom.close();
  if(tableDlg.open) tableDlg.close();
  const m=decodeURIComponent(location.hash.slice(1)).match(/^(.*?)(?::(\d+))?$/);
  show(m[1] in byId ? byId[m[1]] : 0, m[2]!=null ? +m[2] : null);
}
onQuery(document.getElementById('q'),runSearch);
nav.addEventListener('click',e=>{  // clicking the current result again changes no hash, so scroll by hand
  const a=e.target.closest('a'); if(a && terms.length && a.hash===location.hash){ e.preventDefault(); route(); }
});
document.getElementById('menu').addEventListener('click',()=>{ const o=document.getElementById('side').classList.toggle('open'); scrim.classList.toggle('show',o); });
document.addEventListener('keydown',e=>{
  if(e.target.closest?.('input,textarea,[contenteditable]') || document.querySelector('dialog[open]')) return;
  if(e.key==='ArrowRight' && cur<PAGES.length-1) location.hash=PAGES[cur+1].id;
  if(e.key==='ArrowLeft' && cur>0) location.hash=PAGES[cur-1].id || '';
});
window.addEventListener('hashchange',()=>{ if(!takeViewLink()) route(); });
const viaLink=takeViewLink();
route(); buildNav(); drawNoteStatus(); notesSync.run(); if(viewing && !viaLink) notesView.run();
