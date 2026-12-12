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
  }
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
