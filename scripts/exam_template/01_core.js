// ---- Exam, pure part: choosing answers, checking them. No DOM, no storage. ----
const ExamCore=(()=>{
  // Where the AWS documentation contradicts the image, its answer is the one that counts; the other is kept as imageAnswer
  const graded=q=>q.aws_docs?.answer ? {...q,answer:q.aws_docs.answer,imageAnswer:q.answer} : q;
  const usable=qs=>qs.filter(q=>q.answer.length>0).map(graded);
  const isImageAnswer=(q,sel=[])=>!!q.imageAnswer && isCorrect({answer:q.imageAnswer},sel);
  const isCorrect=(q,sel=[])=>sel.length===q.answer.length && q.answer.every(k=>sel.includes(k));
  // Choosing one option of a single-answer question replaces the choice; otherwise it toggles, up to q.select options
  function toggle(q,sel=[],key){
    if(q.select===1) return [key];
    if(sel.includes(key)) return sel.filter(k=>k!==key);
    return sel.length<q.select ? [...sel,key] : sel;
  }
  // right / wrong = the answer was shown, done = chosen but not shown yet, '' = not answered
  function stateOf(q,s){
    const sel=s.answers[q.id]||[];
    return s.checked[q.id] ? (isCorrect(q,sel)?'right':'wrong') : sel.length===q.select ? 'done' : '';
  }
  function progress(qs,s){
    const states=qs.map(q=>stateOf(q,s)), right=states.filter(x=>x==='right').length;
    return {answered:right+states.filter(x=>x==='wrong').length,right};
  }
  // Plain text to paste elsewhere: the question and its options, never the answer; translated when the translation is on
  function asText(q,vi){
    const t=vi&&q.vi;
    return (t?t.question:q.question)+'\n\n'+q.options.map(o=>`${o.key}. ${t?t.options[o.key]:o.text}`).join('\n');
  }
  return {usable,isCorrect,isImageAnswer,toggle,stateOf,progress,asText};
})();
