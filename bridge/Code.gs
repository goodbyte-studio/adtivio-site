// Deployment template only. Set ENQUIRY_SHEET_ID in private Apps Script properties.
// No credentials, endpoint, logs of enquiries or external services are used.
const SCHEMA = ['Enquiry ID','Received at','Status','Business name','Contact name','Email','Phone / WhatsApp','Country / region','Preferred contact','Website type','Existing website','Business goals','Target audience','Pages needed','Features needed','Design references','Brand / content ready','Budget','Currency','Target launch','Additional requirements','Data storage consent','Follow-up consent','Consent version','Owner notes'];
const LIMITS = {business:120,contact:120,email:254,phone:40,region:20,preferred:24,type:40,existing:250,goals:1500,audience:800,pages:800,features:1000,references:800,ready:30,budget:80,currency:3,launch:80,requirements:1000,consent:3,followup:3,consentVersion:10,websiteTrap:0};
function validatedFields(input) {
  const fields={};
  for (const key of Object.keys(input)) if (!(key in LIMITS) || !Object.hasOwn(LIMITS,key)) throw Error('invalid');
  for (const [key,length] of Object.entries(LIMITS)) {
    const values=input[key] || [''];
    if (!Array.isArray(values) || values.length!==1 || typeof values[0]!=='string') throw Error('invalid');
    const value=values[0].trim();
    if (value.length>length || /[\x00-\x08\x0b\x0c\x0e-\x1f]/.test(value)) throw Error('invalid');
    fields[key]=value;
  }
  if (!fields.business || !fields.contact || !fields.goals || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(fields.email) || fields.consent!=='yes' || fields.consentVersion!=='2026-12-29' || !['','yes'].includes(fields.followup)) throw Error('invalid');
  if (!['India','International'].includes(fields.region) || !['INR','USD'].includes(fields.currency) || !['Business website','Shopify or ecommerce','Custom website'].includes(fields.type) || !['Email','Phone / WhatsApp'].includes(fields.preferred) || !['Not yet','Some assets ready','Ready'].includes(fields.ready)) throw Error('invalid');
  if (fields.preferred==='Phone / WhatsApp' && !fields.phone) throw Error('invalid');
  if (fields.existing && !/^https?:\/\/[^\s]+$/i.test(fields.existing)) throw Error('invalid');
  return fields;
}
// Force spreadsheet text, including formulas, number-looking fields and leading zeroes.
function textCell(value) { return value === '' ? '' : "'" + value; }
function enquiryRow(f, id, now) {
  const values=[id,now,'New',f.business,f.contact,f.email,f.phone,f.region,f.preferred,f.type,f.existing,f.goals,f.audience,f.pages,f.features,f.references,f.ready,f.budget,f.currency,f.launch,f.requirements,'yes',f.followup==='yes'?'yes':'no',f.consentVersion,''];
  return values.map((v,i)=>i===1?v:textCell(v));
}
function reply(message) { return ContentService.createTextOutput(message).setMimeType(ContentService.MimeType.TEXT); }
function doPost(e) {
  let lock;
  try {
    if (!e || !e.postData || !/^application\/x-www-form-urlencoded(?:;|$)/i.test(e.postData.type) || e.contentLength<=0 || e.contentLength>30000) return reply('Invalid request.');
    const fields=validatedFields(e.parameters);
    lock=LockService.getScriptLock();
    if (!lock.tryLock(3000)) return reply('Please try again later.');
    const props=PropertiesService.getScriptProperties();
    const id=props.getProperty('ENQUIRY_SHEET_ID');
    if (!id || props.getProperty('ENQUIRIES_ENABLED')!=='yes') return reply('Enquiries are not open.');
    const cache=CacheService.getScriptCache();
    const key='req-'+Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256,JSON.stringify(fields)));
    if (cache.get(key)) return reply('This request was already received.');
    const hour=String(Math.floor(Date.now()/3600000)), rateKey='rate-'+hour;
    const count=Number(cache.get(rateKey)||'0');
    if (!Number.isFinite(count)||count>=20) return reply('Please try again later.');
    cache.put(rateKey,String(count+1),3600);
    const sheet=SpreadsheetApp.openById(id).getSheetByName('Enquiries');
    if (!sheet || JSON.stringify(sheet.getRange(1,1,1,SCHEMA.length).getDisplayValues()[0])!==JSON.stringify(SCHEMA)) return reply('Enquiry service unavailable.');
    sheet.appendRow(enquiryRow(fields,Utilities.getUuid(),new Date()));
    SpreadsheetApp.flush();
    cache.put(key,'1',900);
    return reply('Your mockup request was received. Thank you.');
  } catch (_) { return reply('Request not accepted; please check the details or try again later.'); }
  finally { if(lock && lock.hasLock()) lock.releaseLock(); }
}
