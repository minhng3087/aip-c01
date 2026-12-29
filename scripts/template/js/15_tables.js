// ---- Wide tables: a button opens a copy on the full screen; tables with many columns use smaller text ----
const tableDlg=document.getElementById('tdlg'), tableBox=tableDlg.querySelector('.box');
function tableTools(art){
  art.querySelectorAll('table').forEach(t=>{
    const n=t.rows[0].cells.length;
    if(n<4 || t.closest('.note')) return;
    t.classList.toggle('dense',n>5);
    const b=make('button','','⤢ 拡大',{title:'表を全画面で表示'}), bar=make('div','table-bar');
    b.addEventListener('click',()=>{
      const c=t.cloneNode(true); c.classList.remove('dense'); c.style.setProperty('--cols',n);
      tableBox.replaceChildren(c); tableDlg.showModal(); tableBox.scrollTo(0,0); tableBox.focus();
    });
    bar.append(b); t.before(bar);
  });
}
tableDlg.addEventListener('click',e=>{ if(e.target===tableDlg || e.target.closest('a,.close')) tableDlg.close(); });
