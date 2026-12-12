const {test} = require('node:test');
const assert = require('node:assert/strict');
const {submissionState} = require('../grader/judge.js');
const report = {run_id: '12', run_attempt: '1'};
const run = {id: 12, run_attempt: 1, status: 'completed', conclusion: 'success'};

test('published submission is complete even when grading failed', () => {
  assert.equal(submissionState(run, report).code, 'DONE');
  assert.equal(submissionState({...run, conclusion: 'failure'}, report).code, 'DONE');
});
test('queued and running submissions keep the previous results explicit', () => {
  for (const status of ['queued', 'in_progress', 'waiting']) {
    const state = submissionState({...run, id: 13, status}, report);
    assert.equal(state.code, 'WJ');
    assert.match(state.text, /最後に公開された/);
    assert.doesNotMatch(state.text, /採点中|採点・公開処理中/);
  }
});
test('published result is current while Actions is still finishing', () => {
  const state = submissionState({...run, status: 'in_progress'}, report);
  assert.equal(state.code, 'DONE');
  assert.match(state.text, /公開済み/);
});
test('same commit rerun is not confused with previous attempt', () => {
  assert.equal(submissionState({...run, run_attempt: 2}, report).code, 'PUBLISHING');
});
test('newer completed result waits for publication', () => {
  assert.equal(submissionState({...run, id: 13}, report).code, 'PUBLISHING');
});
test('infrastructure failure and cancellation do not imply AC', () => {
  assert.equal(submissionState({...run, id: 13, conclusion: 'failure'}, report).code, 'ERROR');
  assert.equal(submissionState({...run, id: 13, conclusion: 'cancelled'}, report).code, 'CANCELLED');
  assert.equal(submissionState(null, report).code, 'UNKNOWN');
});
