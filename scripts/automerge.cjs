const fs = require('node:fs');
const {execFileSync} = require('node:child_process');

function eligibility(comparison, results) {
  const files = comparison.files || [];
  if (comparison.status === 'identical' || comparison.status === 'behind' || files.length === 0) {
    return {state:'unchanged', message:'mainに取り込む新しい変更はありません。'};
  }
  if (comparison.status !== 'ahead') {
    return {state:'needs_update', message:'mainの更新をpractice/01へ取り込んでから再提出してください。'};
  }
  if (files.length >= 300 || files.some(file => file.status !== 'modified' || !/^exercises\/\d{2}\/answer\.sql$/.test(file.filename))) {
    return {state:'blocked', message:'解答以外の変更が含まれるため、自動マージしません。'};
  }
  for (const file of files) {
    const id = file.filename.split('/')[1];
    if (!results.some(result => result.id === id && result.verdict === 'AC')) {
      return {state:'blocked', message:'変更した解答にAC以外の判定があるため、自動マージしません。'};
    }
  }
  return {state:'eligible', message:'変更した解答がすべてACです。'};
}

function api(path, method='GET', body) {
  const args = ['api', path, '--method', method];
  if (body) args.push('--input', '-');
  return JSON.parse(execFileSync('gh', args, {input: body ? JSON.stringify(body) : undefined, encoding:'utf8'}));
}

function main() {
  const repo = process.env.GITHUB_REPOSITORY;
  const sha = process.env.GITHUB_SHA;
  let result = {state:'error', message:'自動マージを完了できませんでした。', commit:sha};
  try {
    const report = JSON.parse(fs.readFileSync('report/results.json','utf8'));
    if (report.commit !== sha || report.branch !== 'practice/01' || report.results.some(item => item.status === 'failed')) {
      throw new Error('採点結果が提出コミットと一致しないか、不合格です。');
    }
    const head = api('repos/' + repo + '/git/ref/heads/practice/01');
    if (head.object.sha !== sha) {
      result = {state:'superseded', message:'新しい提出があるため、この提出は自動マージしません。',commit:sha};
      return;
    }
    const comparison = api('repos/' + repo + '/compare/main...' + sha);
    result = {...eligibility(comparison, report.results), commit:sha};
    if (result.state === 'eligible') {
      api('repos/' + repo + '/git/refs/heads/main','PATCH',{sha,force:false});
      result = {state:'merged',message:'ACした解答をmainへ自動マージしました。',commit:sha};
    }
  } catch (error) {
    result = {state:'error',message:'自動マージに失敗しました。' + error.message,commit:sha};
    process.exitCode = 1;
  } finally {
    fs.writeFileSync('merge.json',JSON.stringify(result,null,2)+'\n');
    console.log(result.message);
  }
}
if (require.main === module) main();
module.exports = {eligibility};
