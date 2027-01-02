// Run: node --test tests/exam.test.js
const test=require('node:test'), assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const src=fs.readFileSync(path.join(__dirname,'..','scripts','exam_template','01_core.js'),'utf8');
const C=new Function(src+';return ExamCore')();
const q=(id,answer,chapter='01_a')=>({id,answer,select:answer.length||1,chapter});

test('usable: questions without an answer are left out',()=>{
  assert.deepEqual(C.usable([q('a',['A']),q('b',[])]).map(x=>x.id),['a']);
});
test('usable: the answer of the AWS documentation counts, the one of the image is kept',()=>{
  const [a,b]=C.usable([{...q('a',['A']),aws_docs:{verdict:'contradicts',answer:['D']}},{...q('b',['B']),aws_docs:{verdict:'confirmed'}}]);
  assert.deepEqual([a.answer,a.imageAnswer,b.answer,b.imageAnswer],[['D'],['A'],['B'],undefined]);
  assert.ok(C.isCorrect(a,['D'])); assert.ok(!C.isCorrect(a,['A']));
  assert.ok(C.isImageAnswer(a,['A'])); assert.ok(!C.isImageAnswer(a,['D'])); assert.ok(!C.isImageAnswer(b,['B']));
});
test('isCorrect: order does not matter, partial or extra choices are wrong',()=>{
  const m=q('m',['A','C']);
  assert.ok(C.isCorrect(m,['C','A'])); assert.ok(!C.isCorrect(m,['A'])); assert.ok(!C.isCorrect(m,['A','B']));
  assert.ok(!C.isCorrect(m,['A','C','D'])); assert.ok(!C.isCorrect(m,undefined));
});
test('progress: only shown answers count, a choice alone is "done"',()=>{
  const qs=['a','b','c','d'].map(id=>q(id,['A']));
  const s={answers:{a:['A'],b:['B'],c:['A']},checked:{a:1,b:1}};
  assert.deepEqual(qs.map(x=>C.stateOf(x,s)),['right','wrong','done','']);
  assert.deepEqual(C.progress(qs,s),{answered:2,right:1});
});
test('toggle: single replaces; multiple toggles up to the limit',()=>{
  assert.deepEqual(C.toggle(q('s',['A']),['A'],'B'),['B']);
  const m=q('m',['A','C']);
  assert.deepEqual(C.toggle(m,undefined,'A'),['A']); assert.deepEqual(C.toggle(m,['A','B'],'A'),['B']);
  assert.deepEqual(C.toggle(m,['A','B'],'C'),['A','B']);
});
test('asText: question and options without the answer; the translation replaces the original when on',()=>{
  const m={question:'Q?',options:[{key:'A',text:'a'},{key:'B',text:'b'}],answer:['B'],vi:{question:'H?',options:{A:'x',B:'y'}}};
  assert.equal(C.asText(m),'Q?\n\nA. a\nB. b');
  assert.equal(C.asText(m,true),'H?\n\nA. x\nB. y');
  assert.equal(C.asText({...m,vi:undefined},true),'Q?\n\nA. a\nB. b');
});
