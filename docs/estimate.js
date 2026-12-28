(() => {
  'use strict';
  const get = id => document.getElementById(id);
  const form = get('estimate-form');
  const mode = get('estimate-mode');
  const currency = get('estimate-currency');
  const value = get('estimate-value');
  const cpm = get('estimate-cpm');
  const output = get('estimate-result');
  function setLabels() {
    const budget = mode.value === 'impressions';
    get('estimate-value-label').textContent = budget ? 'Budget (' + currency.value + ')' : 'Target impressions';
    get('estimate-cpm-label').textContent = 'Assumed CPM (' + currency.value + ')';
    value.step = budget ? 'any' : '1';
    output.textContent = '';
    value.removeAttribute('aria-invalid');
    cpm.removeAttribute('aria-invalid');
  }
  function display(number, currencyCode) {
    return new Intl.NumberFormat(currencyCode === 'INR' ? 'en-IN' : 'en-US', {
      maximumFractionDigits: currencyCode ? 2 : 0,
      ...(currencyCode ? { style:'currency',currency:currencyCode, currencyDisplay:'code' } : {})
    }).format(number);
  }
  function validate(field, integer = false) {
    const number = field.valueAsNumber;
    const valid = Number.isFinite(number) && number > 0 && (!integer || Number.isSafeInteger(number));
    field.setAttribute('aria-invalid', String(!valid));
    return valid;
  }
  mode.addEventListener('change', () => { value.value = ''; setLabels(); });
  currency.addEventListener('change', setLabels);
  for (const field of [value,cpm]) field.addEventListener('input', () => {
    output.textContent = '';
    field.removeAttribute('aria-invalid');
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const forBudget = mode.value === 'budget';
    const validValue = validate(value,forBudget);
    const validCPM = validate(cpm);
    if (!validValue || !validCPM) {
      output.textContent = forBudget ? 'Enter a positive whole number of impressions and a positive CPM.' : 'Enter a positive budget and CPM.';
      (validValue ? cpm : value).focus();
      return;
    }
    const result = forBudget ? value.valueAsNumber / 1000 * cpm.valueAsNumber : value.valueAsNumber / cpm.valueAsNumber * 1000;
    if (!Number.isFinite(result) || result > Number.MAX_SAFE_INTEGER || result <= 0) {
      output.textContent = 'The result is outside the supported range. Please enter smaller, realistic values.';
      return;
    }
    if (!forBudget && result < 1) output.textContent = 'Estimated impressions: less than 1.';
    else if (forBudget && result < .01) output.textContent = 'Estimated budget: less than 0.01 ' + currency.value + '.';
    else output.textContent = forBudget
      ? 'Estimated budget: ' + display(result,currency.value) + '.'
      : 'Estimated impressions: ' + display(Math.floor(result)) + '.';
  });
  get('estimate-fields').disabled = false;
  setLabels();
})();
