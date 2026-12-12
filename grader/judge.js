function submissionState(run, report) {
  if (!run) return {code: 'UNKNOWN', text: '提出が見つかりません。下の表は表示中の採点結果です。'};
  const same = String(run.id) === report.run_id && String(run.run_attempt) === report.run_attempt;
  if (run.status !== 'completed') {
    if (same) return {code: 'DONE', text: '採点結果は公開済み · 下の表がこの提出の結果です。Actionsの終了を確認中です。'};
    return {code: 'WJ', text: 'WJ · 提出処理中。下の表は最後に公開された結果です。'};
  }
  if (same) return {code: 'DONE', text: '採点完了 · 下の表がこの提出の結果です。'};
  if (run.conclusion === 'cancelled') return {code: 'CANCELLED', text: '提出の処理がキャンセルされました。下の表は前回の結果です。'};
  if (run.conclusion !== 'success') return {code: 'ERROR', text: '採点または公開に失敗しました。下の表は前回の結果です。実行ログを確認してください。'};
  return {code: 'PUBLISHING', text: '採点完了 · 公開反映待ち。下の表は前回の結果です。'};
}

if (typeof module !== 'undefined') module.exports = {submissionState};

if (typeof document !== 'undefined') {
  const panel = document.querySelector('#submission');
  const report = JSON.parse(document.querySelector('#report-meta').textContent);
  const state = document.querySelector('#submission-state');
  const latest = document.querySelector('#latest-submission');
  const refresh = document.querySelector('#refresh-status');
  fetch('merge.json?run=' + report.run_id, {cache:'no-store'}).then(response => {
    if (!response.ok) throw new Error('マージ状況 HTTP ' + response.status);
    return response.json();
  }).then(merged => {
    document.querySelector('#merge-state').textContent = merged.commit === report.commit ? merged.message : '表示中の結果とマージ情報が異なります。最新状況を確認してください。';
  }).catch(error => { document.querySelector('#merge-state').textContent = 'マージ状況を取得できません: ' + error.message; });
  const checkedAt = document.querySelector('#checked-at');
  checkedAt.setAttribute('role', 'status');

  async function checkSubmission() {
    if (refresh.disabled) return;
    const started = Date.now();
    refresh.disabled = true;
    refresh.setAttribute('aria-busy', 'true');
    refresh.textContent = '確認中…';
    checkedAt.textContent = '最新の提出状況を確認しています。';
    try {
      const url = 'https://api.github.com/repos/' + report.repository + '/actions/workflows/practice.yml/runs?branch=practice%2F01&per_page=5';
      const response = await fetch(url, {headers: {Accept: 'application/vnd.github+json'}});
      if (!response.ok) throw new Error('GitHub API HTTP ' + response.status);
      const data = await response.json();
      const run = data.workflow_runs.find(item => item.event !== 'pull_request');
      const current = submissionState(run, report);
      state.textContent = current.text;
      panel.dataset.state = current.code;
      if (run) {
        latest.textContent = '最新の提出 ' + run.head_sha.slice(0, 7) + ' · ' + new Date(run.created_at).toLocaleString();
        const log = document.querySelector('#submission-log');
        log.href = 'https://github.com/' + report.repository + '/actions/runs/' + run.id;
        log.hidden = false;
      }
      if (run && current.code !== 'DONE') {
        const updated = await fetch('results.json?run=' + run.id + '&attempt=' + run.run_attempt, {cache: 'no-store'});
        if (!updated.ok) throw new Error('採点データ HTTP ' + updated.status);
        const next = await updated.json();
        if (next.run_id === String(run.id) && next.run_attempt === String(run.run_attempt) &&
            (next.run_id !== report.run_id || next.run_attempt !== report.run_attempt)) {
          const target = new URL(location.href);
          target.searchParams.set('run', next.run_id + '-' + next.run_attempt);
          location.replace(target.href);
        }
      }
      checkedAt.textContent = '最終確認 ' + new Date().toLocaleTimeString() + ' · 90秒ごとに自動確認';
    } catch (error) {
      panel.dataset.state = 'UNKNOWN';
      state.textContent = '最新状況を取得できません。下の表は最後に公開された結果です。';
      checkedAt.textContent = error.message;
    } finally {
      refresh.removeAttribute('aria-busy');
      refresh.textContent = '最新状況を確認';
      setTimeout(() => { refresh.disabled = false; }, Math.max(0, 10000 - (Date.now() - started)));
    }
  }

  if (report.branch === 'practice/01' && report.run_id) {
    refresh.hidden = false;
    refresh.addEventListener('click', checkSubmission);
    checkSubmission();
    setInterval(() => { if (!document.hidden) checkSubmission(); }, 90000);
  } else {
    state.textContent = 'ローカル／ブランチ確認用の採点結果です。practice/01への提出状況は公開Pagesで確認してください。';
  }
}
