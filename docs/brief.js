(() => {
  'use strict';
  // Leave empty until the private-sheet bridge is deployed and verified.
  const endpoint = '';
  const active = /^https:\/\/script\.google\.com\/macros\/s\/[A-Za-z0-9_-]+\/exec$/.test(endpoint);
  const form = document.querySelector('#brief-preview');
  const fields = document.querySelector('#brief-fields');
  const steps = [...form.querySelectorAll('.brief-step')];
  const status = document.querySelector('#brief-status');
  const back = document.querySelector('#brief-back');
  const next = document.querySelector('#brief-next');
  const submit = document.querySelector('#brief-submit');
  const names = ['Business','Website scope','Contact and consent'];
  let current = 0;
  const show = (step) => {
    current = step;
    steps.forEach((el, index) => { el.hidden = index !== step; });
    document.querySelector('#step-label').textContent = 'Step ' + (step+1) + ' of 3 · ' + names[step];
    back.hidden = step === 0;
    next.hidden = step === 2;
    submit.hidden = step !== 2;
  };
  const validate = step => [...steps[step].querySelectorAll('input,select,textarea')].every(el => {
    if (!el.checkValidity()) { show(step); el.reportValidity(); return false; }
    return true;
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    if (current !== 2) return;
    if (![0,1,2].every(validate)) return;
    if (!active) {
      status.textContent = 'Preview checked successfully. Nothing was saved or sent.';
      return;
    }
    form.action = endpoint;
    form.method = 'post';
    form.submit();
  });
  // Avoid native validation reporting hidden controls before our step-specific checks.
  form.noValidate = true;
  back.addEventListener('click', () => show(current-1));
  next.addEventListener('click', () => { if (validate(current)) show(current+1); });
  fields.disabled = false;
  if (active) {
    status.textContent = 'Your details will be sent only to the private enquiry spreadsheet after consent.';
    submit.textContent = 'Request free mockup';
  }
  show(0);
})();
