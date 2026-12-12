const {test} = require('node:test');
const assert = require('node:assert/strict');
const {eligibility} = require('../scripts/automerge.cjs');
const change = {status:'ahead', files:[{filename:'exercises/01/answer.sql',status:'modified'}]};
test('only AC answer changes can fast-forward main',()=>{
  assert.equal(eligibility(change,[{id:'01',verdict:'AC'}]).state,'eligible');
  for (const verdict of ['--','WA','RE','TLE']) assert.equal(eligibility(change,[{id:'01',verdict}]).state,'blocked');
  assert.equal(eligibility(change,[]).state,'blocked');
});
test('grader or workflow changes never auto merge',()=>{
  for (const filename of ['grader/core.py','.github/workflows/practice.yml','exercises/01/expected.json']) {
    assert.equal(eligibility({...change,files:[...change.files,{filename,status:'modified'}]},[{id:'01',verdict:'AC'}]).state,'blocked');
  }
});
test('renames, deletion, main divergence and empty changes are handled explicitly',()=>{
  assert.equal(eligibility({...change,files:[{filename:'exercises/01/answer.sql',status:'removed'}]},[]).state,'blocked');
  assert.equal(eligibility({...change,status:'diverged'},[]).state,'needs_update');
  assert.equal(eligibility({...change,status:'identical'},[]).state,'unchanged');
});

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {spawnSync} = require('node:child_process');

test('merge execution uses exactly the tested SHA and never forces the update',()=>{
  const temp=fs.mkdtempSync(path.join(os.tmpdir(),'dojo-merge-'));
  try {
    fs.mkdirSync(path.join(temp,'report'));
    fs.writeFileSync(path.join(temp,'report/results.json'),JSON.stringify({commit:'tested',branch:'practice/01',results:[{id:'01',verdict:'AC',status:'passed'}]}));
    const mock=path.join(temp,'gh');
    fs.writeFileSync(mock,`#!/usr/bin/env node
const fs=require('node:fs');const a=process.argv.slice(2);const body=a.includes('--input')?JSON.parse(fs.readFileSync(0,'utf8')):null;
fs.appendFileSync(process.env.MOCK_LOG,JSON.stringify({args:a,body})+'\\n');
if(a[1].endsWith('/git/ref/heads/practice/01')) console.log(JSON.stringify({object:{sha:process.env.MOCK_HEAD}}));
else if(a[1].includes('/compare/')) console.log(JSON.stringify({status:'ahead',files:[{filename:'exercises/01/answer.sql',status:'modified'}]}));
else console.log(JSON.stringify({object:{sha:body.sha}}));
`);
    fs.chmodSync(mock,0o755);
    const log=path.join(temp,'calls.jsonl');
    const env={...process.env,PATH:temp+path.delimiter+process.env.PATH,GITHUB_REPOSITORY:'owner/repo',GITHUB_SHA:'tested',MOCK_HEAD:'tested',MOCK_LOG:log};
    const script=path.resolve(__dirname,'../scripts/automerge.cjs');
    let run=spawnSync(process.execPath,[script],{cwd:temp,env,encoding:'utf8'});
    assert.equal(run.status,0,run.stderr);
    assert.equal(JSON.parse(fs.readFileSync(path.join(temp,'merge.json'))).state,'merged');
    let calls=fs.readFileSync(log,'utf8').trim().split('\n').map(JSON.parse);
    assert.deepEqual(calls.at(-1).body,{sha:'tested',force:false});
    fs.writeFileSync(log,'');
    run=spawnSync(process.execPath,[script],{cwd:temp,env:{...env,MOCK_HEAD:'newer'},encoding:'utf8'});
    assert.equal(run.status,0);
    assert.equal(JSON.parse(fs.readFileSync(path.join(temp,'merge.json'))).state,'superseded');
    calls=fs.readFileSync(log,'utf8').trim().split('\n').map(JSON.parse);
    assert.ok(calls.every(call=>!call.args.includes('PATCH')));
  } finally {
    fs.rmSync(temp,{recursive:true,force:true});
  }
});
