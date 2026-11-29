#!/usr/bin/env node
/** Checks benchmark report completeness only, not evidence truth or aesthetics. */
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const text=v=>typeof v==='string'&&v.trim().length>0;
const dimensions=['hierarchy','composition','alignment','shapeSpacing','typography','taskClarity','componentConsistency','visualCraft'];
export function validateBenchmark(report){
 const errors=[];
 if(!report||report.schema!==1)return ['Invalid report schema'];
 const statuses=['BASELINE','CALIBRATION','INDEPENDENT_COMPARISON','INCOMPLETE'];
 if(!statuses.includes(report.status))errors.push('Unknown status');
 if(!Array.isArray(report.limitations))errors.push('Missing limitations');
 if(report.status==='INCOMPLETE')return errors;
 for(const k of ['project','baselineCommit','skillRevision','task'])if(!text(report[k]))errors.push('Missing '+k);
 for(const k of ['viewport','theme','locale','dataMode','model','budget'])if(!text(report.environment?.[k]))errors.push('Missing environment '+k);
 if(!Array.isArray(report.runs)||!report.runs.length)return [...errors,'Missing runs'];
 const ids=new Set();
 for(const run of report.runs){
  if(!text(run.id)||ids.has(run.id))errors.push('Missing or duplicate run ID');ids.add(run.id);
  for(const k of ['mode','sourceRevision','sourceEvidence','beforeCapture','afterCapture','buildEvidence','interactionEvidence','executionEvidence'])if(!text(run[k]))errors.push('Missing run '+run.id+' '+k);
  if(!['baseline','maintainer','previous-skill','no-skill','current-skill'].includes(run.mode))errors.push('Unknown run mode');
  if(!['PASS','FAIL','NOT_TESTED'].includes(run.functionalStatus))errors.push('Missing functional status');
  if(!Array.isArray(run.blockers))errors.push('Missing blockers');
 }
 if(report.status==='CALIBRATION'&&!report.runs.some(x=>x.mode==='maintainer'))errors.push('Calibration requires maintainer run');
 if(report.status==='INDEPENDENT_COMPARISON'){
  const current=report.runs.filter(x=>x.mode==='current-skill'),control=report.runs.filter(x=>['previous-skill','no-skill'].includes(x.mode));
  if(!current.length||!control.length||report.runs.some(x=>!['previous-skill','no-skill','current-skill'].includes(x.mode)))errors.push('Independent comparison requires separate current and control agent runs');
  const worktrees=new Set();
  for(const run of report.runs){if(!text(run.independentSession)||!text(run.worktree)||worktrees.has(run.worktree)||!text(run.promptHash)||!text(run.agentTranscript))errors.push('Missing independent run provenance: '+run.id);worktrees.add(run.worktree)}
  if(new Set(report.runs.map(x=>x.independentSession)).size!==report.runs.length||new Set(report.runs.map(x=>x.promptHash)).size!==1)errors.push('Require distinct sessions and matched prompt');
  if(!text(report.review?.reviewer)||!text(report.review?.method)||!Array.isArray(report.review?.ratings))errors.push('Missing independent review');
  else for(const run of report.runs){
   const ratings=report.review.ratings.filter(x=>x.runId===run.id);
   if(ratings.length!==1){errors.push('Missing/duplicate ratings: '+run.id);continue}
   for(const k of dimensions){const x=ratings[0].dimensions?.[k];if(!Number.isInteger(x?.score)||x.score<0||x.score>4||!text(x.evidence))errors.push('Missing rating evidence: '+run.id+' '+k)}
  }
 }
 return errors;
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 try{const report=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const errors=validateBenchmark(report);console.log(JSON.stringify({status:errors.length?'INVALID':'REPORT_COMPLETE_NOT_CERTIFIED',errors},null,2));process.exitCode=errors.length?1:0}catch(e){console.error(e.message);process.exitCode=2}
}
