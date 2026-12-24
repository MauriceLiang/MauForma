#!/usr/bin/env node
/** Whole-page and component integration review contract; never certifies aesthetics. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {validateFormControlReview} from './validate_form_control_review.mjs';

const key=c=>JSON.stringify([c.code,[...c.paths].sort()]);
const informationCodes=new Set(['AMBIGUOUS_LINK_LABEL_REVIEW','PAGE_IDENTITY_NECESSITY_REVIEW','NAV_HEADING_SEMANTIC_REVIEW','PAGE_INTRO_NECESSITY_REVIEW','NOTICE_PRESERVATION_REVIEW','DUPLICATE_NAV_ENTRY_REVIEW','REPEATED_TITLE_ROLE_REVIEW']);
const boundaryCodes=new Set(['LOCAL_REDUNDANT_BOUNDARY_REVIEW','LOCAL_SEPARATOR_SATURATION_REVIEW','LOCAL_NESTED_FRAME_REVIEW','LOCAL_CARD_COLLECTION_REVIEW','CONTENT_SURFACE_DOMINANCE_REVIEW']);
const groupingCodes=new Set(['LOCAL_REPEATED_FIELD_REVIEW','LOCAL_INFORMATION_OWNER_REVIEW']);
const patterns=new Set(['open-flow','list','table','master-detail','canvas','gallery','dashboard','sequence-hierarchy','conversation-evidence','narrative','mixed','other']);
const useful=s=>typeof s==='string'&&s.trim().length>=8&&!/^(looks good|looks fine|better ux|consistent|not a problem|正常|没问题|更美观|统一风格)$/i.test(s.trim());
export function validatePageDesignReview(before,after,review){
 const issues=[];
 function collect(report,label){
  const m=new Map();
  if(report?.verification!=='NOT_VERIFIED'||!report.coverage?.rootFound||!Array.isArray(report.candidates)){issues.push(label+': missing composition audit');return m}
  if(!Number.isInteger(report.regionalComposition?.regions)||report.regionalComposition.regions<1)issues.push(label+': missing regional composition inventory');
  for(const field of ['cardCollections','cardShells'])if(!Number.isInteger(report.regionalComposition?.[field])||report.regionalComposition[field]<0)issues.push(label+': missing card inventory '+field);
  if(Number.isInteger(report.regionalComposition?.cardCollections)&&report.regionalComposition.cardCollections!==report.candidates.filter(c=>c?.code==='LOCAL_CARD_COLLECTION_REVIEW').length)issues.push(label+': card collection inventory mismatch');
  const inventory=report.regionalComposition?.contentSurfaces;
  if(!inventory||!Number.isInteger(inventory.shellCount)||!Number.isInteger(inventory.outerShellCount)||!Number.isInteger(inventory.maxDepth)||inventory.shellCount<0||inventory.outerShellCount<0||inventory.outerShellCount>inventory.shellCount||inventory.maxDepth<0||inventory.maxDepth>inventory.shellCount||!Array.isArray(inventory.shells)||inventory.shells.length!==inventory.outerShellCount||new Set(inventory.shells.map(s=>s?.path)).size!==inventory.outerShellCount||inventory.shells.some(s=>typeof s?.path!=='string'||!s.path||!Number.isInteger(s.nestedShells)||s.nestedShells<0||![s.scopeShare,s.viewportShare].every(n=>Number.isFinite(n)&&n>=0&&n<=1))||![inventory.scopeCoverage,inventory.viewportCoverage].every(n=>Number.isFinite(n)&&n>=0&&n<=1))issues.push(label+': missing or invalid content surface inventory');
  for(const field of ['gradientSurfaces','translucentSurfaces','backdropFilteredSurfaces'])if(!Number.isInteger(report.regionalComposition?.material?.[field])||report.regionalComposition.material[field]<0)issues.push(label+': missing material inventory '+field);
  if(!Number.isInteger(report.regionalComposition?.paintedBadges)||report.regionalComposition.paintedBadges<0)issues.push(label+': missing auxiliary inventory');
  for(const field of ['multilineEditors','explicitActionTargets','explicitNotices'])if(!Number.isInteger(report.regionalComposition?.experience?.[field])||report.regionalComposition.experience[field]<0)issues.push(label+': missing experience inventory '+field);
  for(const c of report.candidates){
   if(typeof c?.code!=='string'||!Array.isArray(c.paths)||!c.paths.length||c.paths.some(p=>typeof p!=='string'||!p)){issues.push(label+': malformed candidate');continue}
   const k=key(c);if(m.has(k))issues.push(label+': duplicate candidate '+k);m.set(k,c);
  }
  return m;
 }
 const b=collect(before?.composition,'before'),a=collect(after?.composition,'after'),d=new Map();
 const afterShellPaths=new Set((after?.composition?.regionalComposition?.contentSurfaces?.shells||[]).map(s=>s.path));
 if(!useful(review?.scope)||!useful(review?.activeSkillEvidence))issues.push('Missing scope or actual loaded Skill path/revision evidence');
 for(const field of ['productTask','layoutContract','shapeContract','actionProportions','wholePageEvidence','contentReview','scrollAndResponsiveEvidence']){
  if(!useful(review?.[field]))issues.push('Missing '+field);
 }
 for(const field of ['orientationEvidence','semanticStructureEvidence','protectedMeaningEvidence'])if(!useful(review?.informationNecessity?.[field]))issues.push('Missing information necessity '+field);
 for(const field of ['ownershipEvidence','groupingEvidence','boundaryEvidence','rhythmEvidence','localVisualEvidence','componentStateEvidence'])if(!useful(review?.regionalComposition?.[field]))issues.push('Missing regional composition '+field);
 if(!patterns.has(review?.layoutSelection?.primaryPattern))issues.push('Missing or unknown primary layout archetype');
 for(const field of ['dataTaskEvidence','alternativeEvidence','surfaceStrategy','disclosureEvidence','implementationEvidence'])if(!useful(review?.layoutSelection?.[field]))issues.push('Missing layout selection '+field);
 for(const field of ['contentMapEvidence','focalHierarchyEvidence','openCompositionEvidence','matchedRenderEvidence','contentPreservationEvidence','sourceStructureEvidence'])if(!useful(review?.contentDrivenComposition?.[field]))issues.push('Missing content-driven composition '+field);
 for(const field of ['taskTrace','chosenPattern','alternativeEvidence','riskRecoveryEvidence','responsiveInteractionEvidence','actualBehaviorEvidence'])if(!useful(review?.interactionSelection?.[field]))issues.push('Missing interaction selection '+field);
 const art=review?.artDirectionEvidence;
 for(const field of ['intent','expression','alternativeTradeoff','referenceTransfer','stateContinuity','afterCritique'])if(!useful(art?.[field]))issues.push('Missing advanced craft evidence '+field);
 if(!['applied','rejected','not-applicable'].includes(art?.referenceStatus))issues.push('Missing explicit study applicability');
 if(art?.referenceStatus==='applied'&&(!useful(art?.referencePath)||!useful(art?.applicationEvidence)))issues.push('Applied study requires actual reference and source/render transfer evidence');
 for(const field of ['shapeEvidence','auxiliaryEvidence','typographyEvidence','colorMaterialEvidence','fallbackEvidence'])if(!useful(review?.visualLanguage?.[field]))issues.push('Missing contextual visual language '+field);
 for(const field of ['patternEvidence','capabilityScopeEvidence','workspaceEvidence','compositeEvidence','noticeTimingEvidence','outcomeEvidence'])if(!useful(review?.experienceIntegration?.[field]))issues.push('Missing product experience '+field);
 if(!Array.isArray(review?.decisions))issues.push('Missing composition decisions');
 else for(const x of review.decisions){
  if(typeof x?.code!=='string'||!Array.isArray(x.paths)||!x.paths.length||x.paths.some(p=>typeof p!=='string'||!p)){issues.push('Malformed decision');continue}
  const k=key(x);if(d.has(k))issues.push('Duplicate decision '+k);d.set(k,x);
  if(!b.has(k)&&!a.has(k))issues.push('Unobserved decision '+k);
 }
 for(const k of new Set([...b.keys(),...a.keys()])){
  const x=d.get(k);
  if(!x){issues.push('UNREVIEWED '+k);continue}
  if(!useful(x.reason)||!useful(x.evidence))issues.push('MISSING_EVIDENCE '+k);
  const retainedSurface=x.code==='CONTENT_SURFACE_DOMINANCE_REVIEW'&&x.paths.some(p=>afterShellPaths.has(p));
  if(x.decision==='fixed'){if(a.has(k)||retainedSurface)issues.push('STILL_PRESENT '+k);if(['PAGE_INTRO_NECESSITY_REVIEW','NOTICE_PRESERVATION_REVIEW'].includes(x.code)&&!useful(x.preservationEvidence))issues.push('MISSING_REQUIRED_MEANING_REVIEW '+k)}
  else if(x.decision==='intentional'){if(!a.has(k)&&!retainedSurface)issues.push('STALE_EXCEPTION '+k);if(!useful(x.taskNecessity))issues.push('EXCEPTION_NEEDS_TASK_NECESSITY '+k);if(informationCodes.has(x.code)&&(!useful(x.informationLoss)||!useful(x.placementReason)))issues.push('NECESSITY_AND_PLACEMENT_EVIDENCE_REQUIRED '+k)}
  else issues.push('INVALID_DECISION '+k);
  if(x.decision==='intentional'&&boundaryCodes.has(x.code)&&!useful(x.boundaryNecessity))issues.push('BOUNDARY_NECESSITY_EVIDENCE_REQUIRED '+k);
  if(x.decision==='intentional'&&x.code==='LOCAL_CARD_COLLECTION_REVIEW'&&!useful(x.alternativeEvidence))issues.push('CARD_LAYOUT_ALTERNATIVE_REQUIRED '+k);
  if(x.code==='CONTENT_SURFACE_DOMINANCE_REVIEW'){
   if(!useful(x.alternativeEvidence)||!useful(x.preservationEvidence)||!useful(x.sourceStructureEvidence))issues.push('CONTENT_SURFACE_COMPARISON_REQUIRED '+k);
   if(x.decision==='intentional'&&!useful(x.independentObjectEvidence))issues.push('CONTENT_SURFACE_ROLE_REQUIRED '+k);
  }
  if(x.code==='CROSS_REGION_ACTION_TARGET_REVIEW'&&!useful(x.scopeEvidence))issues.push('CROSS_REGION_ACTION_SCOPE_REQUIRED '+k);
  if(x.code==='CROSS_REGION_NOTICE_TIMING_REVIEW'&&(!useful(x.preservationEvidence)||!useful(x.timingEvidence)))issues.push('NOTICE_MEANING_AND_TIMING_REQUIRED '+k);
  if(x.code==='LOCAL_COMPOSITE_EDITOR_REVIEW'&&!useful(x.behaviorEvidence))issues.push('COMPOSITE_EDITOR_BEHAVIOR_REQUIRED '+k);
  if(x.decision==='fixed'&&groupingCodes.has(x.code)&&!useful(x.preservationEvidence))issues.push('LOCAL_DATA_PRESERVATION_REQUIRED '+k);
  if(x.code==='LOCAL_DISCLOSURE_REVIEW'&&!useful(x.behaviorEvidence))issues.push('DISCLOSURE_BEHAVIOR_EVIDENCE_REQUIRED '+k);
 }
 const form=validateFormControlReview(before?.forms,after?.forms,review?.forms);
 issues.push(...form.issues.map(x=>'FORM: '+x));
 const controls=after?.forms?.selectionInventory;
 if(!controls||!Number.isInteger(controls.nativeSelect)||!Number.isInteger(controls.customOrLibrarySelection)||controls.nativeSelect<0||controls.customOrLibrarySelection<0)issues.push('Missing actual rendered selection inventory');
 const implementations=review?.selectionImplementations;
 const nativeCount=controls?.nativeSelect||0,customCount=controls?.customOrLibrarySelection||0;
 if(!Array.isArray(implementations))issues.push('Missing selection implementation inventory');
 else {
  const seen=new Set();let native=0,custom=0;
  for(const x of implementations){
   if(typeof x?.path!=='string'||!x.path.trim()||seen.has(x.path)){issues.push('Missing or duplicate rendered control path');continue}
   seen.add(x.path);
   if(!useful(x.sourceEvidence)||!useful(x.openEvidence)||!useful(x.behaviorEvidence))issues.push('Missing actual source/open/behavior evidence: '+x.path);
   if(x.strategy==='native'){native++;if(!useful(x.nativeNecessity))issues.push('Native selection needs explicit necessity: '+x.path)}
   else if(x.strategy==='component'){custom++;if(!useful(x.componentOwner)||!useful(x.importOrPrimitiveEvidence))issues.push('Missing actual component import/wrapper/primitive evidence: '+x.path)}
   else issues.push('Unknown selection implementation strategy: '+x.path);
  }
  if(native!==nativeCount||custom!==customCount)issues.push('Rendered selection counts do not match source implementation inventory');
  const inventory=after?.forms?.selectionControls;
  if(!Array.isArray(inventory))issues.push('Missing rendered selection paths');
  else {
   const expected=new Map(inventory.map(x=>[x.path,x.implementation]));
   if(expected.size!==inventory.length||inventory.length!==nativeCount+customCount)issues.push('Invalid rendered selection path inventory');
   for(const x of implementations)if(expected.get(x.path)!==(x.strategy==='native'?'native_select':'custom_or_library_selection'))issues.push('Source-to-rendered control mismatch: '+x.path);
  }
 }
 return {passed:!issues.length,status:issues.length?'REVIEW_BLOCKED':'REVIEW_COMPLETE_NOT_VISUALLY_VERIFIED',issues,counts:{before:b.size,after:a.size,decisions:d.size},note:'Review completeness only. Actual source integration, screenshots, browser interaction and semantic judgment require independent verification.'};
}
function cli(){
 const args=process.argv.slice(2),opts={};for(let i=0;i<args.length;i+=2)opts[args[i].slice(2)]=args[i+1];
 if(!opts.before||!opts.after||!opts.review)throw Error('Usage: --before before.json --after after.json --review review.json');
 const read=f=>JSON.parse(fs.readFileSync(path.resolve(f),'utf8'));
 const result=validatePageDesignReview(read(opts.before),read(opts.after),read(opts.review));console.log(JSON.stringify(result,null,2));process.exitCode=result.passed?0:1;
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{cli()}catch(e){console.error(e);process.exitCode=2}}
