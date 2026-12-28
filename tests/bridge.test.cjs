const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const path=require('node:path');
const rows=[],cache=new Map();
let enabled='yes', sheetId='fictional-synthetic-sheet', locked=false;
const env=vm.createContext({
  ContentService:{MimeType:{TEXT:'text'},createTextOutput:t=>({setMimeType:()=>t})},
  LockService:{getScriptLock:()=>({tryLock:()=>{locked=true;return true},hasLock:()=>locked,releaseLock:()=>{locked=false}})},
  PropertiesService:{getScriptProperties:()=>({getProperty:k=>k==='ENQUIRY_SHEET_ID'?sheetId:enabled})},
  CacheService:{getScriptCache:()=>({get:k=>cache.get(k),put:(k,v)=>cache.set(k,v)})},
  Utilities:{DigestAlgorithm:{SHA_256:'SHA_256'},computeDigest:(_,s)=>s,base64EncodeWebSafe:s=>s,getUuid:()=>'synthetic-id'},
  SpreadsheetApp:{openById:id=>{assert.equal(id,sheetId);return {getSheetByName:()=>({getRange:()=>({getDisplayValues:()=>[vm.runInContext('SCHEMA',env)]}),appendRow:r=>rows.push(r)})}},flush:()=>{}}
});
vm.runInContext(fs.readFileSync(path.join(__dirname,'../bridge/Code.gs'),'utf8'),env);
const sample={business:['=IMPORTXML("fake")'],contact:['Synthetic Person'],email:['test@example.invalid'],region:['India'],preferred:['Email'],type:['Business website'],goals:['Example goal'],ready:['Not yet'],currency:['INR'],consent:['yes'],consentVersion:['2026-12-29']};
function call(p){env.e={postData:{type:'application/x-www-form-urlencoded'},contentLength:100,parameters:p};return vm.runInContext('doPost(e)',env)}
assert.match(call({...sample,consent:['no']}),/not accepted/);
assert.match(call({...sample,websiteTrap:['bot']}),/not accepted/);
assert.match(call({...sample,email:['a','b']}),/not accepted/);
assert.match(call({...sample,sheetId:['unexpected']}),/not accepted/);
assert.equal(rows.length,0);
enabled='no';assert.match(call(sample),/not open/);assert.equal(rows.length,0);
enabled='yes';assert.match(call(sample),/received/);assert.equal(rows.length,1);
assert.equal(rows[0].length,25);assert.equal(rows[0][3],"'=IMPORTXML(\"fake\")");assert.equal(rows[0][22],"'no");
assert.match(call(sample),/already received/);assert.equal(rows.length,1);
for(let i=0;i<19;i++) assert.match(call({...sample,business:['Synthetic '+i]}),/received/);
assert.match(call({...sample,business:['Rate limit']}),/try again later/);assert.equal(rows.length,20);
assert.equal(locked,false);
console.log('Synthetic bridge validation, consent, formula safety, duplicate, rate and disabled mode checks passed (no Google calls).');
