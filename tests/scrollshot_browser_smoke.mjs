import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const root = mkdtempSync(join(tmpdir(), 'mauforma-scroll-'));
const script = fileURLToPath(new URL('../scripts/scrollshot.mjs', import.meta.url));
try {
  const page = join(root, 'index.html');
  writeFileSync(page, '<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><title>Original test scene</title><style>html,body{margin:0;background:#eee;color:#222;font-family:system-ui}section{height:150vh}h1{margin:0} @media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}</style><section><h1>Start</h1></section><section style="background:#ccc">Middle</section><section style="background:#aaa">End</section>');
  const out = join(root, 'shots');
  const result = spawnSync(process.execPath, [script,page,out,'--stops','0,50,100','--wait','50','--settle','50','--reduced'], {encoding:'utf8', timeout:90000});
  assert.equal(result.status,0,result.stdout+'\n'+result.stderr);
  const report = JSON.parse(readFileSync(join(out,'report.json'),'utf8'));
  for(const key of ['desktop','mobile','reduced-desktop','reduced-mobile']){
    assert.ok(report.views[key],key);
    assert.equal(report.views[key].shots.length,3);
    assert.ok(report.views[key].shots.every(s=>s.reached));
    assert.equal(report.views[key].sideways.sideways,false);
  }
  const invalid = spawnSync(process.execPath,[script,page,out,'--only','invalid'],{encoding:'utf8'});
  assert.equal(invalid.status,2);
  writeFileSync(page,'<!doctype html><title>Broken scene</title><script>throw new Error("test sentinel")</script><h1>Broken</h1>');
  const broken = spawnSync(process.execPath,[script,page,join(root,'broken'),'--only','desktop','--wait','50','--settle','50'],{encoding:'utf8',timeout:60000});
  assert.equal(broken.status,1,broken.stdout+'\n'+broken.stderr);
  console.log('Scroll checkpoint synthetic fixture passed; not product verification.');
} finally { rmSync(root,{recursive:true,force:true}); }
