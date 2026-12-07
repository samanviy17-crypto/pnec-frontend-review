// Print the current rendered checklist, including collapsed and filtered items.
(() => {
  const output = document.querySelector('.pnec-print-checklist');
  const trigger = document.querySelector('[data-print-checklist]');
  if (!output || !trigger) return;

  function node(tag, text) {
    const element = document.createElement(tag);
    element.textContent = text;
    return element;
  }

  function render() {
    const title = document.querySelector('main h1')?.textContent.trim();
    const categories = document.querySelectorAll('[data-print-category]');
    if (!categories.length) {
      output.replaceChildren(node('h1', title), node('p', window.PNECLocale.t('The checklist is still loading.')));
      return false;
    }
    const content = document.createDocumentFragment();
    content.append(node('h1', title));
    for (const category of categories) {
      const section = document.createElement('section');
      section.append(node('h2', category.querySelector('[data-print-category-name]').textContent.trim()));
      const list = document.createElement('ul');
      for (const item of category.querySelectorAll('[data-print-item]')) {
        const control = item.querySelector('input[type="checkbox"], [role="checkbox"]');
        const checked = control.checked ?? control.getAttribute('aria-checked') === 'true';
        const row = document.createElement('li');
        const mark = node('span', checked ? '✓' : '');
        mark.className = 'pnec-print-check';
        mark.setAttribute('role', 'img');
        mark.setAttribute('aria-label', window.PNECLocale.t(checked ? 'Checked' : 'Unchecked'));
        const label = item.querySelector('[data-print-item-name]').textContent.trim();
        const qty = item.querySelector('.checklist-item-qty')?.textContent.trim();
        row.append(mark, node('span', qty ? label + ' · ' + qty : label));
        list.append(row);
      }
      section.append(list);
      content.append(section);
    }
    output.replaceChildren(content);
    return true;
  }

  trigger.addEventListener('click', () => {
    if (render()) window.print();
  });
  window.addEventListener('beforeprint', render);
})();
