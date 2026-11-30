export function normalizeRussianPhone(value) {
  if (typeof value !== "string" || /[^\d+()\s-]/.test(value))
    throw new Error("Введите российский номер: +7 (XXX)-XXX-XX-XX");
  let digits = value.replace(/\D/g, "");
  if (digits.length === 11 && /^[78]/.test(digits)) digits = digits.slice(1);
  if (!/^\d{10}$/.test(digits))
    throw new Error("Введите 10 цифр номера после +7");
  return "+7" + digits;
}
export function displayRussianPhone(value) {
  try {
    const d = normalizeRussianPhone(value).slice(2);
    return `+7 (${d.slice(0, 3)})-${d.slice(3, 6)}-${d.slice(6, 8)}-${d.slice(8)}`;
  } catch {
    return "";
  }
}

export function formatPhoneInput(value) {
  const raw = String(value || '').trim();
  let digits = raw.replace(/\D/g, '');
  if (raw.startsWith('+7') || (/^[78]/.test(digits) && digits.length !== 10)) {
    digits = digits.slice(1);
  }
  digits = digits.slice(0, 10);
  if (!digits) return raw ? '+7' : '';
  let result = '+7 (' + digits.slice(0, 3);
  if (digits.length >= 3) result += ') ';
  if (digits.length > 3) result += digits.slice(3, 6);
  if (digits.length > 6) result += '-' + digits.slice(6, 8);
  if (digits.length > 8) result += '-' + digits.slice(8, 10);
  return result;
}

export function bindPhoneInputs(root = document) {
  const isPhone = el => el instanceof HTMLInputElement && el.type === 'tel';
  const apply = (input, raw, caret = raw.length) => {
    if (!raw || raw === '+') input.dataset.phoneStart = '1';
    const count = raw.slice(0, caret).replace(/\D/g, '').length;
    const atEnd = caret >= raw.length;
    input.value = formatPhoneInput(raw);
    let position = input.value.length;
    if (!atEnd) {
      let seen = 0;
      position = Math.min(2, input.value.length);
      for (let i = 0; i < input.value.length; i++) {
        if (/\d/.test(input.value[i]) && ++seen >= count) {
          position = Math.max(2, i + 1);
          break;
        }
      }
    }
    if (document.activeElement === input) input.setSelectionRange(position, position);
    const complete = /^\+7 \(\d{3}\) \d{3}-\d{2}-\d{2}$/.test(input.value);
    input.setCustomValidity(input.value && !complete ? 'Введите 10 цифр номера после +7' : '');
  };
  root.addEventListener('focusin', e => {
    if (!isPhone(e.target)) return;
    const input = e.target;
    if (!input.value) apply(input, '+7');
    else apply(input, input.value);
    input.dataset.phoneStart = input.value === '+7' ? '1' : '0';
  });
  root.addEventListener('beforeinput', e => {
    if (!isPhone(e.target)) return;
    const input = e.target;
    if (e.inputType === 'insertText') {
      if (e.data && /[^\d+()\s-]/.test(e.data)) {
        e.preventDefault();
        return;
      }
      if (input.dataset.phoneStart === '1' && input.value === '+7' && /^[78]$/.test(e.data || '')) {
        e.preventDefault();
        input.dataset.phoneStart = '0';
        return;
      }
      if (/\d/.test(e.data || '')) input.dataset.phoneStart = '0';
    }
    if (input.selectionStart !== input.selectionEnd) return;
    const pos = input.selectionStart;
    const backward = e.inputType === 'deleteContentBackward';
    const forward = e.inputType === 'deleteContentForward';
    if (!backward && !forward) return;
    if (backward && pos <= 2 && input.value.startsWith('+7')) {
      e.preventDefault();
      return;
    }
    let index = backward ? pos - 1 : pos;
    if (/\d/.test(input.value[index] || '')) return;
    while (index >= 2 && index < input.value.length && !/\d/.test(input.value[index])) index += backward ? -1 : 1;
    if (index >= 2 && index < input.value.length) {
      e.preventDefault();
      apply(input, input.value.slice(0, index) + input.value.slice(index + 1), backward ? index : pos);
      input.dispatchEvent(new Event('input', {bubbles: true}));
    }
  });
  root.addEventListener('paste', e => {
    if (!isPhone(e.target) || !e.clipboardData) return;
    e.preventDefault();
    const input = e.target;
    const text = e.clipboardData.getData('text');
    if (text.trim().startsWith('+') && !text.trim().startsWith('+7')) {
      input.setCustomValidity('Введите российский номер с кодом +7');
      return;
    }
    const full = text.replace(/\D/g, '').length >= 10;
    const raw = full || input.value === '+7' ? text : input.value.slice(0, input.selectionStart) + text + input.value.slice(input.selectionEnd);
    apply(input, raw);
    input.dataset.phoneStart = '0';
    input.dispatchEvent(new Event('input', {bubbles: true}));
  });
  for (const event of ['input', 'change']) root.addEventListener(event, e => {
    if (isPhone(e.target)) apply(e.target, e.target.value, e.target.selectionStart ?? e.target.value.length);
  });
  root.addEventListener('focusout', e => {
    if (!isPhone(e.target)) return;
    if (e.target.value === '+7') e.target.value = '';
    apply(e.target, e.target.value);
  });
}
