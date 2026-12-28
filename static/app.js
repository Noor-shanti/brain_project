document.querySelectorAll('form[data-confirm-change]').forEach((form) => {
  form.addEventListener('submit', (event) => {
    const field = form.elements[form.dataset.confirmChange];
    if (field.value.trim() !== form.dataset.original) {
      if (!window.confirm(form.dataset.confirmMessage)) { event.preventDefault(); return; }
      form.elements.confirmed.value = '1';
    }
  });
});
document.querySelectorAll('[data-paid-toggle]').forEach((checkbox) => {
  const block = checkbox.form.querySelector('[data-paid-date]');
  const update = () => { block.hidden = !checkbox.checked; };
  checkbox.addEventListener('change', update);
  update();
});
