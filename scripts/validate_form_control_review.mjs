#!/usr/bin/env node
/** Mechanical candidate-review closure. Evidence descriptions are not proof. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const key=c=>JSON.stringify([c.code,[...c.paths].sort()]);
const specific=s=>typeof s==='string'&&s.trim().length>=8&&!/^(looks good|looks fine|better ux|same style|not a problem|正常|没问题|更美观)$/i.test(s.trim());
export function validateFormControlReview(before,after,review){
 const issues=[];
 function collect(report,name){
  const map=new Map();
  if(report?.verification!=='NOT_VERIFIED'||!report.coverage?.rootFound||!Array.isArray(report.candidates)){issues.push(name+': missing real audit root/candidate inventory');return map}
  for(const c of report.candidates){
   if(typeof c?.code!=='string'||!Array.isArray(c.paths)||!c.paths.length||c.paths.some(p=>typeof p!=='string'||!p)){issues.push(name+': invalid candidate');continue}
   const k=key(c);if(map.has(k))issues.push(name+': duplicate candidate '+k);map.set(k,c);
  }
  return map;
 }
 const b=collect(before,'before'),a=collect(after,'after'),d=new Map();
 if(!specific(review?.scope))issues.push('Missing matched route/viewport/theme/state scope');
 if(!specific(review?.interactionEvidence))issues.push('Missing actual closed/open and interaction evidence, or explicit no-selection rationale');
 if(!Array.isArray(review?.decisions))issues.push('Missing decisions');
 else for(const x of review.decisions){
  if(typeof x?.code!=='string'||!Array.isArray(x.paths)||!x.paths.length||x.paths.some(p=>typeof p!=='string'||!p)){issues.push('Malformed decision');continue}
  const k=key(x);if(d.has(k))issues.push('Duplicate decision '+k);d.set(k,x);
  if(!b.has(k)&&!a.has(k))issues.push('Unobserved decision '+k);
 }
 for(const k of new Set([...b.keys(),...a.keys()])){
  const x=d.get(k),c=a.get(k)||b.get(k);
  if(!x){issues.push('UNREVIEWED '+k);continue}
  if(!specific(x.reason)||!specific(x.evidence))issues.push('MISSING_EVIDENCE '+k);
  if(x.decision==='fixed'){
   if(a.has(k))issues.push('STILL_PRESENT '+k);
  }else if(x.decision==='intentional'){
   if(!a.has(k))issues.push('STALE_EXCEPTION '+k);
   if(c.code==='NATIVE_POPUP_EVIDENCE_REQUIRED'){
    if(!specific(x.platform)||!specific(x.openPopupEvidence)||!specific(x.nativeNecessity))issues.push('NATIVE_EXCEPTION_REQUIRES_TARGET_PLATFORM_OPEN_EVIDENCE_AND_NECESSITY '+k);
   }
   if(c.code==='MIXED_SELECTION_OWNERSHIP_REVIEW'&&(!specific(x.ownership)||!specific(x.openPopupEvidence)))issues.push('MIXED_EXCEPTION_REQUIRES_OWNERSHIP_AND_OPEN_EVIDENCE '+k);
  }else issues.push('INVALID_DECISION '+k);
 }
 return {passed:issues.length===0,status:issues.length?'REVIEW_BLOCKED':'REVIEW_COMPLETE_NOT_VISUALLY_VERIFIED',issues,counts:{before:b.size,after:a.size,decisions:d.size},note:'Mechanical closure only; validate evidence, semantics, keyboard and real data effects independently.'};
}
function main(){
 const args=process.argv.slice(2),opts={};for(let i=0;i<args.length;i+=2)opts[args[i].slice(2)]=args[i+1];
 if(!opts.before||!opts.after||!opts.review)throw Error('Usage: --before before.json --after after.json --review review.json');
 const read=f=>JSON.parse(fs.readFileSync(path.resolve(f),'utf8'));
 const result=validateFormControlReview(read(opts.before),read(opts.after),read(opts.review));console.log(JSON.stringify(result,null,2));process.exitCode=result.passed?0:1;
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{main()}catch(e){console.error(e);process.exitCode=2}}
