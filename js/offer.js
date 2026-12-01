/*
 * offer.js — wires the "build your quote" widget to offer-spec.js.
 *
 * Pure maths lives in offer-spec.js (unit-tested); this file only builds the
 * controls, updates the live quote band on change, and pushes the chosen
 * scope into the contact form via prefillContact() (defined in main.js).
 * If offer-spec or the form are missing, it quietly does nothing.
 */
(function () {
  if (typeof document === 'undefined') return;
  const S = (typeof window !== 'undefined' && window.OfferSpec) || null;
  const tool = document.getElementById('offer-tool');
  const quote = document.getElementById('offer-quote');
  if (!S || !tool || !quote) return;

  function el(tag, cls, html) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (html != null) n.innerHTML = html;
    return n;
  }

  // 1. Service picker.
  const selWrap = el('div', 'offer-field');
  selWrap.appendChild(el('label', 'offer-label', 'What do you want to build?'));
  const sel = el('select', 'offer-select');
  sel.id = 'offer-service';
  for (const s of S.SERVICES) {
    const o = el('option', null, s.name);
    o.value = s.id;
    sel.appendChild(o);
  }
  selWrap.appendChild(sel);
  tool.appendChild(selWrap);

  // 2. Scope groups (each a set of radio pills). Fixed-fee services hide them.
  const scopeWrap = el('div', 'offer-scopes');
  const scopeState = {};
  for (const group of S.SCOPE) {
    const g = el('div', 'offer-field');
    g.dataset.scope = group.id;
    g.appendChild(el('span', 'offer-label', group.label));
    const row = el('div', 'offer-choices');
    group.choices.forEach((c, i) => {
      const id = `offer-${group.id}-${c.id}`;
      const label = el('label', 'offer-choice');
      const radio = el('input');
      radio.type = 'radio';
      radio.name = `scope-${group.id}`;
      radio.value = c.id;
      radio.id = id;
      if (i === 0) radio.checked = true;
      radio.addEventListener('change', update);
      scopeState[group.id] = c.id;
      label.appendChild(radio);
      label.appendChild(el('span', null, c.label));
      row.appendChild(label);
    });
    g.appendChild(row);
    scopeWrap.appendChild(g);
  }
  tool.appendChild(scopeWrap);

  // 3. Live quote box + send button.
  quote.appendChild(el('div', 'offer-band', ''));
  const note = el('p', 'offer-note',
    'Indicative only — the fixed price is agreed on the free call, same as every other package.');
  quote.appendChild(note);
  const send = el('button', 'btn btn-primary offer-send', 'Send this as an enquiry');
  send.type = 'button';
  send.addEventListener('click', sendEnquiry);
  quote.appendChild(send);

  function currentEstimate() {
    for (const group of S.SCOPE) {
      const checked = tool.querySelector(`input[name="scope-${group.id}"]:checked`);
      scopeState[group.id] = checked ? checked.value : group.choices[0].id;
    }
    return S.estimate(sel.value, scopeState);
  }

  function update() {
    const q = currentEstimate();
    // Hide scope questions for the fixed-fee review — there is nothing to scale.
    const svc = S.service(sel.value);
    scopeWrap.style.display = svc.fixed ? 'none' : '';
    quote.querySelector('.offer-band').textContent = S.quoteLine(q);
    quote.dataset.low = q.low;
    quote.dataset.high = q.high;
    quote.classList.toggle('offer-fixed', !!q.fixed);
  }

  function enquiryBody(q, line) {
    return `Hi Vijay,\n\nI'd like ${q.service.toLowerCase()}.\n\n${line}\n(Chosen scope: ${describeScope()})\n\nMy details:\n`;
  }

  function sendEnquiry() {
    const q = currentEstimate();
    const line = S.quoteLine(q);
    const subject = q.service + ' enquiry';
    const subj = document.getElementById('subject');
    const msg = document.getElementById('message');
    if (subj) {
      // The contact form is on this page (the Contact page): fill it in place.
      subj.value = subject;
      if (msg) msg.value = enquiryBody(q, line);
      if (typeof prefillContact === 'function') prefillContact(subject);
      setTimeout(() => { if (msg) msg.focus(); }, 650);
    } else {
      // Quote tool is on another page: hand the enquiry to the Contact page.
      const url = 'contact.html?subject=' + encodeURIComponent(subject)
                + '&message=' + encodeURIComponent(enquiryBody(q, line));
      window.location.href = url;
    }
  }

  function describeScope() {
    const svc = S.service(sel.value);
    if (svc.fixed) return 'fixed-fee review';
    const bits = [];
    for (const group of S.SCOPE) {
      const chosen = group.choices.find((c) => c.id === scopeState[group.id]);
      if (chosen && chosen.mult > 1) bits.push(chosen.label);
    }
    return bits.length ? bits.join(', ') : 'standalone, code-only, my data, standard schedule';
  }

  sel.addEventListener('change', update);
  update();
})();
