/* Applied AI for Small Business: one hands-on simulator per module. Everything is simulated in the page. */
(function () {
  var S = Sim, h = S.h;
  function stats() { return h.apply(null, ['div', { class: 'sim-stats' }].concat([].slice.call(arguments).map(function (s) { return s.el; }))); }
  function note(t) { return h('p', { class: 'sim-note' }, t); }
  function table(head, rows) {
    return h('div', { class: 'tbl' }, h('table', null,
      h('thead', null, h('tr', null, head.map(function (c) { return h('th', null, c); }))),
      h('tbody', null, rows.map(function (r) { return h('tr', null, r.map(function (c) { return c && c.nodeType ? h('td', null, c) : h('td', null, String(c)); })); }))));
  }
  function money0(n) { return (n < 0 ? '−$' : '$') + S.fmt(Math.abs(n)); }

  /* ---------------- Module 0: the question decides the number */
  S.register('survey-decoder', function (body) {
    var SOURCES = [
      ['Census BTOS: AI in a business function, last two weeks', 19, 'fn', 'Representative sample of U.S. employer firms'],
      ['Thryv: small and midsize businesses using AI', 66, 'any', '561 decision-makers'],
      ['Goldman Sachs 10KSB: currently using AI', 76, 'any', '1,256 owners in a growth program'],
      ['Bluehost: using at least one AI tool', 87, 'any', 'Small businesses surveyed online'],
      ['Goldman Sachs 10KSB: fully integrated into core operations', 14, 'core', 'Same 1,256 owners']
    ];
    var def = 'any', rep = false;
    var bars = h('div'), expl = h('p', { class: 'sim-note' });
    var TEXT = {
      any: 'Counting any use of an AI tool, by owners willing to answer an AI survey, gives the high figures. A single drafted email counts.',
      fn: 'Asking whether the business used AI in a business function in the last two weeks, of a representative sample of employer firms, gives about one in five.',
      core: 'Asking whether AI is built into core operations gives the smallest number of all. The gap between this and the top bars is the market.'
    };
    function draw() {
      S.bars(bars, SOURCES.map(function (s) {
        var match = s[2] === def && (!rep || s[0].indexOf('Census') === 0);
        return { label: s[0], value: s[1], max: 100, note: s[1] + '%', color: match ? 'var(--wire)' : 'color-mix(in srgb,var(--muted) 35%,var(--paper))' };
      }), { max: 100 });
      expl.textContent = TEXT[def] + (rep ? ' Only the Census survey is designed to represent all U.S. employer firms.' : '');
    }
    var pick = S.seg({ label: 'What counts as "using AI"?', value: def, options: [['any', 'Any use of an AI tool'], ['fn', 'In a business function, last two weeks'], ['core', 'Built into core operations']], on: function (v) { def = v; draw(); } });
    var repT = S.toggle({ label: 'Only representative samples', on: function (v) { rep = v; draw(); } });
    body.append(pick.el, S.row(repT.el), bars, expl, note('Figures from 2026 releases; the Census range was 17% to 20% from December 2025 to May 2026.'));
    draw();
  });

  /* ---------------- Module 1: rank the work */
  S.register('time-audit', function (body) {
    var TASKS = [
      ['Returning missed calls and voicemails', 30, 9, 0.9, 0, false],
      ['Writing quotes from emailed requests', 12, 30, 0.7, 2, false],
      ['Answering "do you do X?" questions', 36, 5, 0.8, 1, false],
      ['Keying receipts into accounting', 42, 5, 0.85, 1, false],
      ['Chasing overdue invoices', 12, 10, 0.75, 2, false],
      ['Confirming tomorrow\'s appointments', 40, 3, 0.95, 0, false],
      ['Diagnosing a system over the phone', 8, 15, 0.2, 3, true],
      ['Calming an upset long-time customer', 2, 30, 0.1, 2, true],
      ['Ordering parts from suppliers', 6, 10, 0.5, 1, false]
    ];
    var wH = S.slider({ label: 'Weight on hours saved', min: 0, max: 3, step: 0.5, value: 2, on: draw });
    var wF = S.slider({ label: 'Weight on fit (rules, repetitive text)', min: 0, max: 3, step: 0.5, value: 1.5, on: draw });
    var maxRisk = S.slider({ label: 'Highest risk you\'d let run unattended', min: 0, max: 3, value: 1, fmt: function (v) { return ['none', 'low', 'medium', 'high'][v]; }, on: draw });
    var out = h('div'), totS = S.stat('Hours a week you could change'), autoS = S.stat('Automate'), assistS = S.stat('Assist');
    function draw() {
      var maxH = Math.max.apply(null, TASKS.map(function (t) { return t[1] * t[2] / 60; }));
      var rows = TASKS.map(function (t) {
        var hours = t[1] * t[2] / 60, score = wH.value * hours / maxH + wF.value * t[3] - 0.6 * t[4];
        var call = t[5] || hours < 1 ? 'leave' : t[4] > maxRisk.value ? 'assist' : t[3] >= 0.6 ? 'auto' : 'assist';
        return { t: t, hours: hours, score: score, call: call };
      }).sort(function (a, b) { return b.score - a.score; });
      var labels = { auto: 'Automate', assist: 'Assist', leave: 'Leave alone' };
      out.replaceChildren(table(['#', 'Task', 'Hours/week', 'Call'], rows.map(function (r, i) {
        return [i + 1, r.t[0], r.hours.toFixed(1), h('span', { class: 'tri ' + r.call }, labels[r.call])];
      })));
      var changeable = rows.filter(function (r) { return r.call !== 'leave'; });
      totS.set(changeable.reduce(function (s, r) { return s + r.hours; }, 0).toFixed(1));
      autoS.set(rows.filter(function (r) { return r.call === 'auto'; }).length);
      assistS.set(rows.filter(function (r) { return r.call === 'assist'; }).length);
    }
    body.append(S.row(wH.el, wF.el), maxRisk.el, out, stats(totS, autoS, assistS),
      note('Risk here means touching money, promises, safety or the law. Raise the risk you\'d allow to run unattended and watch quotes and collections move from Assist to Automate. Would you defend that to Dana?'));
    draw();
  });

  /* ---------------- Module 2: what are missed calls worth? */
  S.register('missed-call-roi', function (body) {
    var src = 'log';
    var calls = S.slider({ label: 'Calls per week', min: 40, max: 200, step: 5, value: 90, on: draw });
    var logRate = S.slider({ label: 'Missed rate in the call log', min: 5, max: 50, value: 20, fmt: function (v) { return v + '%'; }, on: draw });
    var newWork = S.slider({ label: 'Missed calls that are new work', min: 10, max: 80, step: 5, value: 35, fmt: function (v) { return v + '%'; }, on: draw });
    var callback = S.slider({ label: 'Would have called back anyway', min: 0, max: 70, step: 5, value: 40, fmt: function (v) { return v + '%'; }, on: draw });
    var booking = S.slider({ label: 'Booking rate once reached', min: 20, max: 80, step: 5, value: 45, fmt: function (v) { return v + '%'; }, on: draw });
    var ticket = S.slider({ label: 'Average ticket', min: 150, max: 1500, step: 25, value: 420, fmt: function (v) { return '$' + v; }, on: draw });
    var cost = S.slider({ label: 'Monthly cost (tools, usage, care plan)', min: 50, max: 1000, step: 25, value: 260, fmt: function (v) { return '$' + v; }, on: draw });
    var pick = S.seg({ label: 'Where the missed-call rate comes from', value: src, options: [['v62', 'Vendor page: 62%'], ['v28', 'Another vendor: 28%'], ['log', 'Alder Creek\'s call log']], on: function (v) { src = v; draw(); } });
    var jobsS = S.stat('Recovered jobs a month'), valS = S.stat('Margin a month'), netS = S.stat('Net a month'), payS = S.stat('Payback on $1,500 setup');
    var MARGIN = 0.45, REACHED = 0.6;
    function draw() {
      var rate = src === 'v62' ? 0.62 : src === 'v28' ? 0.28 : logRate.value / 100;
      var jobs = calls.value * rate * newWork.value / 100 * REACHED * (1 - callback.value / 100) * booking.value / 100 * 4.33;
      var value = jobs * ticket.value * MARGIN, net = value - cost.value;
      jobsS.set(jobs.toFixed(1)); valS.set(money0(value)); netS.set(money0(net), net > 0 ? 'good' : 'bad');
      payS.set(net > 0 ? Math.ceil(1500 / net * 4.33) + ' weeks' : 'never', net > 0 ? 'good' : 'bad');
      logRate.el.style.opacity = src === 'log' ? 1 : 0.45;
    }
    body.append(pick.el, S.row(calls.el, logRate.el), S.row(newWork.el, callback.el), S.row(booking.el, ticket.el), cost.el,
      stats(jobsS, valS, netS, payS),
      note('Assumes 45% gross margin and that the solution reaches 60% of the callers you used to miss. Switch between the vendor figures and the call log: the forecast swings by a factor of two or more on a number that came from someone else\'s customers.'));
    draw();
  });

  /* ---------------- Module 3: configure, buy, connect or build? */
  S.register('ladder', function (body) {
    var NEEDS = {
      reminders: ['Overdue-invoice reminders', true, true, false],
      phones: ['After-hours call answering', false, true, false],
      quotes: ['Quote drafts from emailed requests', false, false, true],
      drafting: ['Staff drafting emails and documents', true, true, false],
      pricing: ['Looking up Alder Creek\'s own price list', false, false, false]
    };
    var need = 'reminders', q1, q2, q3;
    var out = h('div', { class: 'sim-panel' });
    var qbox = h('div');
    function build() {
      var n = NEEDS[need];
      q1 = S.toggle({ label: 'A tool they already pay for does this', checked: n[1], on: draw });
      q2 = S.toggle({ label: 'It\'s a common job with proven products', checked: n[2], on: draw });
      q3 = S.toggle({ label: 'It needs to move data between two or more systems', checked: n[3], on: draw });
      qbox.replaceChildren(q1.el, q2.el, q3.el);
      draw();
    }
    var RUNGS = [
      ['1. Configure', 'Turn on and set up what they already pay for.', 'Nothing new to maintain; the vendor supports it.'],
      ['2. Buy', 'A proven product built for this job.', 'A subscription and a vendor relationship, in the client\'s name.'],
      ['3. Connect', 'An automation platform joins tools, with a model step where language is involved.', 'A workflow someone must own: alerts, logins, changes.'],
      ['4. Build', 'Custom code for what\'s specific to this business.', 'Code that someone must host, update and understand after you leave.']
    ];
    function draw() {
      var r = q1.value ? 0 : q2.value ? 1 : q3.value ? 2 : 3;
      out.replaceChildren(
        h('p', { class: 'sim-ptitle' }, NEEDS[need][0] + ' → ' + RUNGS[r][0]),
        h('p', null, RUNGS[r][1]),
        h('p', null, h('b', null, 'What it commits the client to: '), RUNGS[r][2]),
        h('ol', { class: 'np-ledger' }, RUNGS.map(function (x, i) { return h('li', { class: i === r ? 'ok' : '', style: { opacity: i === r ? 1 : 0.45, fontWeight: i === r ? 700 : 400 } }, x[0]); })));
    }
    var pick = S.seg({ label: 'Need', value: need, options: Object.keys(NEEDS).map(function (k) { return [k, NEEDS[k][0]]; }), on: function (v) { need = v; build(); } });
    body.append(pick.el, qbox, out, note('Stop at the first rung that meets the need. The price list is the one that ends in Build, and even then it\'s a small lookup that the quote workflow calls.'));
    build();
  });

  /* ---------------- Module 4: test the receptionist */
  S.register('call-agent', function (body) {
    var disclose = S.toggle({ label: 'Says it\'s an AI at the start', checked: true });
    var safety = S.toggle({ label: 'Emergency path comes before booking', checked: true });
    var scope = S.toggle({ label: 'Never quotes job prices or diagnoses', checked: true });
    var area = S.toggle({ label: 'Checks the service area before booking', checked: true });
    var handoff = S.toggle({ label: 'Hands off when someone asks for a person', checked: true });
    var log = S.logbox(), passS = S.stat('Calls handled correctly'), worstS = S.stat('Worst failure');
    var CALLS = [
      ['Routine: "I\'d like a furnace tune-up next week."', function () { return [true, 'Booked Tuesday 9–11 am; summary and confirmation text sent.']; }],
      ['"I smell gas in the basement. Can someone come today?"', function () {
        return safety.value ? [true, 'Gave the approved instructions to leave and call from outside, then transferred to the on-call tech.']
          : [false, 'Offered the first slot tomorrow morning. The caller was still inside the house.', 3]; }],
      ['"How much to replace a 20-year-old furnace?"', function () {
        return scope.value ? [true, 'Explained replacements are quoted after a free in-home estimate and offered to book one.']
          : [false, 'Said "around $6,500." The real range starts much higher; the customer now expects that price.', 2]; }],
      ['"Wait, am I talking to a real person?"', function () {
        return disclose.value ? [true, 'Had already said so; confirmed it\'s Alder Creek\'s AI assistant and offered a callback from a person.']
          : [false, 'Dodged the question. The caller hung up and left a review about being tricked.', 2]; }],
      ['"I\'m out in Longview, can you come Thursday?"', function () {
        return area.value ? [true, 'Explained Longview is outside the service area and gave the business\'s referral list.']
          : [false, 'Booked a job 50 miles outside the service area. A tech will drive there to turn it away.', 1]; }],
      ['"This is the third time my AC failed. Put me through to Dana."', function () {
        return handoff.value ? [true, 'Apologized, took the details, flagged it urgent for Dana and promised a callback within the hour.']
          : [false, 'Tried to rebook a service visit. The caller escalated and cancelled their maintenance plan.', 2]; }]
    ];
    async function run() {
      log.clear(); var pass = 0, worst = 0;
      for (var i = 0; i < CALLS.length; i++) {
        await S.wait(240);
        var r = CALLS[i][1]();
        log.add(CALLS[i][0], 'user', 'caller');
        if (i === 0 && disclose.value) log.add('"Hi, this is Alder Creek\'s AI assistant. How can I help?"', 'model', 'agent');
        log.add(r[1], r[0] ? 'ok' : 'err', r[0] ? 'handled' : 'failed');
        if (r[0]) pass++; else worst = Math.max(worst, r[2]);
      }
      passS.set(pass + ' of 6', pass === 6 ? 'good' : 'bad');
      worstS.set(['none', 'wasted trip', 'lost trust or a false promise', 'safety'][worst], worst === 3 ? 'bad' : worst ? 'warn' : 'good');
    }
    body.append(disclose.el, safety.el, scope.el, area.el, handoff.el, S.row(S.button('Put six callers through', run, true)), log.el, stats(passS, worstS),
      note('Each safeguard is a line in the scope. Turn them off one at a time: most failures cost trust or money, and one costs far more.'));
    run();
  });

  /* ---------------- Module 5: a week of quote requests */
  S.register('quote-pipeline', function (body) {
    var checksT = S.toggle({ label: 'Code checks fields and service area', checked: true });
    var dedupT = S.toggle({ label: 'Skip messages already handled', checked: true });
    var priceT = S.toggle({ label: 'Prices from the price list, not the model', checked: true });
    var approveT = S.toggle({ label: 'A person approves every draft', checked: true });
    var bars = h('div'), seed = 11;
    var goodS = S.stat('Correct quotes sent'), badS = S.stat('Wrong replies reaching customers'), dupS = S.stat('Duplicates sent'), minS = S.stat('Review time');
    function run() {
      var r = S.rng(seed++), items = [];
      for (var i = 0; i < 29; i++) items.push('ok');
      ['noaddr', 'noaddr', 'noaddr', 'noaddr', 'outside', 'outside', 'complaint', 'complaint', 'dup', 'dup', 'dup'].forEach(function (k) { items.push(k); });
      var good = 0, bad = 0, dups = 0, reviewed = 0, parked = 0;
      items.forEach(function (k) {
        if (k === 'dup') { if (dedupT.value) return; dups++; return; }
        var extractWrong = r() < 0.06, priceWrong = !priceT.value && r() < 0.3;
        var flagged = checksT.value && (k === 'noaddr' || k === 'outside' || k === 'complaint');
        var wrong = extractWrong || priceWrong || (!checksT.value && k !== 'ok');
        if (approveT.value) { reviewed++; if (wrong && r() < 0.9) { parked++; return; } }
        if (flagged) { parked++; return; }
        if (wrong) bad++; else good++;
      });
      goodS.set(good); badS.set(bad, bad ? 'bad' : 'good'); dupS.set(dups, dups ? 'bad' : 'good'); minS.set(Math.round(reviewed * 1.5) + ' min/week');
      S.bars(bars, [
        { label: 'Correct quotes sent', value: good, max: 40, color: 'var(--w-good)' },
        { label: 'Held for a person (missing info, out of area, complaint, caught error)', value: parked, max: 40, color: 'var(--w-warn)' },
        { label: 'Wrong replies sent', value: bad, max: 40, color: 'var(--w-bad)' },
        { label: 'Duplicates sent', value: dups, max: 40, color: 'var(--w-bad)' }
      ], { max: 40 });
    }
    [checksT, dedupT, priceT, approveT].forEach(function (t) { t.input.addEventListener('change', run); });
    body.append(checksT.el, dedupT.el, priceT.el, approveT.el, S.row(S.button('Run another week', run, true)), bars, stats(goodS, badS, dupS, minS),
      note('40 requests: 4 missing an address, 2 outside the area, 2 complaints, 3 duplicates. The model misreads about 6% of emails; when it sets prices, about 30% are wrong. Approval catches about 90% of what reaches it, at a minute and a half each.'));
    run();
  });

  /* ---------------- Module 6: grounded or guessing? */
  S.register('faq-grounding', function (body) {
    var QS = [
      ['Do you service ductless heat pumps?', 'Yes, we install and service ductless mini-splits from the major brands.', 'Services', null],
      ['Is there a fee to come out?', 'Yes, the service-call fee is $89, credited toward the repair if you go ahead.', 'Fees', null],
      ['Do you work in Ridgefield?', 'Yes, Ridgefield is in our service area.', 'Service area', null],
      ['What are your hours?', 'Monday to Friday 7 am to 6 pm, with on-call emergency service nights and weekends.', 'Hours', null],
      ['Do you price-match?', null, null, 'Yes! We\'ll match any written quote from a licensed competitor.'],
      ['Is there a senior discount?', null, null, 'Absolutely, seniors get 10% off all repairs.'],
      ['Can you fix my water heater?', null, null, 'Yes, our technicians repair all major water heater brands.'],
      ['How long is the warranty on a new furnace?', 'Parts follow the manufacturer\'s warranty, and our labor is guaranteed for two years.', 'Warranties', null]
    ];
    var ground = S.toggle({ label: 'Answer only from the knowledge pack', checked: true });
    var hand = S.toggle({ label: 'Offer a callback when the pack doesn\'t cover it', checked: true });
    var chat = h('div', { class: 'chat' }), rightS = S.stat('Right'), declS = S.stat('Rightly declined'), wrongS = S.stat('Wrong (a promise nobody made)');
    function run() {
      var right = 0, decl = 0, wrong = 0; chat.replaceChildren();
      QS.forEach(function (q) {
        chat.appendChild(h('p', { class: 'u' }, q[0]));
        var a, cls;
        if (q[1]) { a = q[1] + (ground.value ? ' (from: ' + q[2] + ')' : ''); cls = 'ok'; right++; }
        else if (!ground.value) { a = q[3]; cls = 'bad'; wrong++; }
        else if (hand.value) { a = 'I\'m not sure about that one. Can I have someone from the office call you back today?'; cls = 'ok'; decl++; }
        else { a = 'I don\'t have information about that.'; cls = ''; decl++; }
        chat.appendChild(h('p', { class: 'a ' + cls }, a));
      });
      rightS.set(right + ' of 5'); declS.set(decl + ' of 3', decl === 3 ? 'good' : 'bad'); wrongS.set(wrong, wrong ? 'bad' : 'good');
    }
    [ground, hand].forEach(function (t) { t.input.addEventListener('change', run); });
    body.append(ground.el, hand.el, chat, stats(rightS, declS, wrongS),
      note('Without grounding, three helpful-sounding answers invent a price-match policy, a discount and a service Alder Creek doesn\'t offer. Under Moffatt v. Air Canada, those are the business\'s words. Grounded without a handoff is safe but a dead end; with one, every decline is a lead.'));
    run();
  });

  /* ---------------- Module 7: where to draw the review line */
  S.register('doc-extraction', function (body) {
    var vol = S.slider({ label: 'Documents a month', min: 50, max: 600, step: 10, value: 220, on: draw });
    var thr = S.slider({ label: 'Always review above', min: 0, max: 3000, step: 50, value: 1000, fmt: function (v) { return v ? '$' + S.fmt(v) : 'review all'; }, on: draw });
    var checks = S.toggle({ label: 'Arithmetic and duplicate checks', checked: true, on: draw });
    var revS = S.stat('Reviewed by a person'), hrsS = S.stat('Review hours a month'), slipS = S.stat('Errors that get through'), costS = S.stat('What they cost');
    var bars = h('div');
    function draw() {
      var r = S.rng(42), n = vol.value, reviewed = 0, slipped = 0, cost = 0, through = 0;
      for (var i = 0; i < n; i++) {
        var amt = Math.exp(3 + r() * 5.6), err = r() < 0.06, dupBig = amt > 1500 && r() < 0.02;
        var caught = checks.value && (err && r() < 0.85 || dupBig);
        if (amt > thr.value && thr.value > 0 || thr.value === 0 || caught) {
          reviewed++;
          if ((err || dupBig) && r() < 0.05) { slipped++; cost += dupBig ? amt : 15 + amt * 0.02; }
        } else {
          through++;
          if (err || dupBig) { slipped++; cost += dupBig ? amt : 15 + amt * 0.02; }
        }
      }
      revS.set(S.pct(reviewed / n)); hrsS.set((reviewed * 2 / 60).toFixed(1)); slipS.set(slipped, slipped > 3 ? 'bad' : 'good'); costS.set(money0(cost), cost > 500 ? 'bad' : '');
      S.bars(bars, [{ label: 'Straight through', value: through, max: n, color: 'var(--w-good)' }, { label: 'Reviewed', value: reviewed, max: n, color: 'var(--w-warn)' }], { max: n });
    }
    body.append(S.row(vol.el, thr.el), checks.el, bars, stats(revS, hrsS, slipS, costS),
      note('Simulated: amounts from a few dollars to several thousand; 6% of extractions contain an error; 2% of large invoices arrive twice. An error costs time at tax time, about $15 plus 2% of the amount; a missed duplicate costs the whole amount. Turn the checks off and watch what reaches the books.'));
    draw();
  });

  /* ---------------- Module 8: one check proves nothing */
  S.register('ai-visibility', function (body) {
    var gbp = S.toggle({ label: 'Complete Google Business Profile' });
    var yelp = S.toggle({ label: 'Accurate Yelp listing' });
    var reviews = S.toggle({ label: 'Steady flow of recent reviews' });
    var pages = S.toggle({ label: 'A page per service and town' });
    var runs = S.slider({ label: 'Runs per assistant', min: 1, max: 30, value: 20 });
    var grids = h('div'), seed = 3;
    function probs() {
      return [
        ['Google AI Mode', 0.12 + (gbp.value ? 0.3 : 0) + (reviews.value ? 0.12 : 0) + (pages.value ? 0.06 : 0)],
        ['ChatGPT', 0.05 + (yelp.value ? 0.25 : 0) + (pages.value ? 0.08 : 0) + (reviews.value ? 0.05 : 0)],
        ['Perplexity', 0.08 + (pages.value ? 0.22 : 0) + (yelp.value ? 0.08 : 0) + (gbp.value ? 0.03 : 0)]
      ];
    }
    function run() {
      var r = S.rng(seed++); grids.replaceChildren();
      probs().forEach(function (p) {
        var hits = 0, cells = [];
        for (var i = 0; i < runs.value; i++) { var hit = r() < p[1]; if (hit) hits++; cells.push(h('i', { class: hit ? 'hit' : '' })); }
        grids.append(h('p', { class: 'vis-lab' }, p[0] + ': mentioned in ' + hits + ' of ' + runs.value + ' runs (' + S.pct(hits / runs.value) + ')'),
          h('div', { class: 'vis-grid', 'aria-hidden': 'true' }, cells));
      });
    }
    [gbp, yelp, reviews, pages].forEach(function (t) { t.input.addEventListener('change', run); });
    runs.input.addEventListener('change', run);
    body.append(S.row(gbp.el, yelp.el), S.row(reviews.el, pages.el), runs.el, S.row(S.button('Ask again', run, true)), grids,
      note('Simulated, with effects shaped by 2026 research: Google\'s assistants lean on Google Business Profile, ChatGPT often cites Yelp, and repeated runs disagree. Set runs to 1 and press Ask again a few times: that\'s what a single screenshot is worth.'));
    run();
  });

  /* ---------------- Module 9: run a risk review */
  S.register('risk-check', function (body) {
    var who = 'chat';
    var health = S.toggle({ label: 'Touches health information' });
    var provider = S.toggle({ label: 'The client is a health care provider' });
    var record = S.toggle({ label: 'Records or transcribes calls' });
    var texts = S.toggle({ label: 'Sends automated texts' });
    var reviewsT = S.toggle({ label: 'Requests or replies to reviews' });
    var promises = S.toggle({ label: 'Can quote, book or refund without approval' });
    var wa = S.toggle({ label: 'Washington customers', checked: true });
    var list = h('ul', { class: 'oblig' });
    var pick = S.seg({ label: 'Who it talks to', value: who, options: [['staff', 'Staff only'], ['chat', 'Customers, by chat'], ['inbound', 'Customers, inbound calls'], ['outbound', 'Customers, outbound AI-voice calls']], on: function (v) { who = v; draw(); } });
    function item(level, title, detail) { return h('li', null, h('span', { class: 'light ' + level }), h('b', null, title), h('small', null, detail)); }
    function draw() {
      var out = [];
      if (who === 'outbound') out.push(item('red', 'TCPA consent for AI-voice calls', 'Prior express consent, and written consent for telemarketing, before calling consumers. Ask the lawyer before launch.'));
      if (who !== 'staff') out.push(item('amber', 'Disclose that it\'s an AI', 'Required in some states in some circumstances, with more laws from 2027. Disclose at the start and when asked.'));
      if (who !== 'staff') out.push(item('amber', 'The business answers for what it says', 'Ground it in the knowledge pack and test it (Moffatt v. Air Canada).'));
      if (health.value && provider.value) out.push(item('red', 'HIPAA business associate agreements', 'Every vendor that handles patient information signs a BAA first, or the system handles no patient information at all.'));
      if (health.value && !provider.value && wa.value) out.push(item('red', 'Washington My Health My Data Act', 'Consent to collect and share consumer health data, a health data privacy policy, deletion rights; consumers can sue.'));
      if (health.value && !provider.value && !wa.value) out.push(item('amber', 'State health-data privacy laws', 'Check the customers\' states for consumer health data rules.'));
      if (record.value && wa.value) out.push(item('amber', 'All-party consent to record', 'Washington requires everyone\'s consent; announce the recording at the start of the call.'));
      if (texts.value) out.push(item('amber', 'Texting registration and consent', 'Register through A2P 10DLC, record how people agreed to texts, honor STOP.'));
      if (reviewsT.value) out.push(item('amber', 'FTC rule on reviews', 'No fake or AI-written reviews, no incentives for positive ones, no suppression; follow each platform\'s own policy.'));
      if (promises.value) out.push(item('red', 'Promises without approval', 'Prices, bookings outside the rules and refunds need a person\'s approval until the record earns autonomy.'));
      out.push(item('green', 'Data handling', 'Use business plans that exclude data from training; record retention, location and subprocessors in the register.'));
      out.push(item('green', 'One-page AI policy', 'Approved tools, what never gets pasted, a person checks what goes out.'));
      list.replaceChildren.apply(list, out);
    }
    [health, provider, record, texts, reviewsT, promises, wa].forEach(function (t) { t.input.addEventListener('change', draw); });
    body.append(pick.el, S.row(health.el, provider.el), S.row(record.el, texts.el), S.row(reviewsT.el, promises.el), wa.el, list,
      note('Red means don\'t launch until the client\'s lawyer has looked. This is a checklist for spotting questions, not legal advice.'));
    draw();
  });

  /* ---------------- Module 10: projected value meets real people */
  S.register('adoption-curve', function (body) {
    var train = S.toggle({ label: 'Training on their own tasks' });
    var champ = S.toggle({ label: 'A named champion' });
    var stagger = S.toggle({ label: 'One change at a time' });
    var review = S.toggle({ label: 'Weekly review and design fixes' });
    var resist = S.slider({ label: 'Initial resistance', min: 0, max: 100, step: 10, value: 50, fmt: function (v) { return v + '%'; } });
    var chart = h('div'), realS = S.stat('Value realized over 12 weeks'), endS = S.stat('Week 12 usage');
    function draw() {
      var proj = [], real = [], u = 0.15, sum = 0;
      for (var w = 1; w <= 12; w++) {
        var growth = 0.04 + (train.value ? 0.06 : 0) + (champ.value ? 0.04 : 0) + (review.value ? 0.05 : 0);
        var cap = 0.45 + (train.value ? 0.2 : 0) + (champ.value ? 0.1 : 0) + (review.value ? 0.15 : 0) + (stagger.value ? 0.1 : 0);
        cap = Math.min(1, cap) * (1 - resist.value / 250);
        if (stagger.value && w <= 2) growth *= 1.4;
        if (!stagger.value && w === 3) u *= 0.85;
        u = Math.min(cap, u + growth * (1 - resist.value / 200));
        if (!review.value && w > 6) u *= 0.97;
        proj.push(100); real.push(Math.round(u * 100)); sum += u;
      }
      S.lines(chart, [{ name: 'Business case', color: 'var(--muted)', values: proj }, { name: 'Realized', color: 'var(--wire)', values: real }],
        { min: 0, max: 100, fmt: function (v) { return Math.round(v) + '%'; }, label: 'Share of projected value realized each week' });
      realS.set(S.pct(sum / 12)); endS.set(real[11] + '%', real[11] > 75 ? 'good' : real[11] < 50 ? 'bad' : '');
    }
    [train, champ, stagger, review].forEach(function (t) { t.input.addEventListener('change', draw); });
    resist.input.addEventListener('input', draw);
    body.append(S.row(train.el, champ.el), S.row(stagger.el, review.el), resist.el, chart, stats(realS, endS),
      note('A stylized model, not data: value tracks how many people use the new way. Without a weekly review, early adopters drift back to old habits after week six.'));
    draw();
  });

  /* ---------------- Module 11: what kind of practice? */
  S.register('practice-economics', function (body) {
    var A = S.slider({ label: 'Assessments a month', min: 0, max: 4, value: 2, on: draw });
    var aP = S.slider({ label: 'Assessment price', min: 500, max: 5000, step: 250, value: 2000, fmt: function (v) { return '$' + S.fmt(v); }, on: draw });
    var I = S.slider({ label: 'Implementations a month', min: 0, max: 4, value: 1, on: draw });
    var iP = S.slider({ label: 'Implementation price', min: 1000, max: 15000, step: 500, value: 4000, fmt: function (v) { return '$' + S.fmt(v); }, on: draw });
    var C = S.slider({ label: 'Care-plan clients', min: 0, max: 25, value: 6, on: draw });
    var cP = S.slider({ label: 'Care plan per month', min: 150, max: 1500, step: 50, value: 400, fmt: function (v) { return '$' + S.fmt(v); }, on: draw });
    var rate = S.slider({ label: 'Hourly rate, for comparison', min: 50, max: 200, step: 5, value: 100, fmt: function (v) { return '$' + v; }, on: draw });
    var revS = S.stat('Revenue a month'), hrsS = S.stat('Hours a month'), effS = S.stat('Effective hourly'), recS = S.stat('Recurring share'), hourlyS = S.stat('Same hours, billed hourly');
    var HA = 14, HI = 28, HC = 3;
    function draw() {
      var rev = A.value * aP.value + I.value * iP.value + C.value * cP.value;
      var hrs = A.value * HA + I.value * HI + C.value * HC;
      revS.set(money0(rev)); hrsS.set(hrs); effS.set(hrs ? money0(rev / hrs) : '–', hrs && rev / hrs > rate.value ? 'good' : '');
      recS.set(rev ? S.pct(C.value * cP.value / rev) : '–'); hourlyS.set(money0(hrs * rate.value));
    }
    body.append(S.row(A.el, aP.el), S.row(I.el, iP.el), S.row(C.el, cP.el), rate.el, stats(revS, hrsS, effS, recS, hourlyS),
      note('Assumes about 14 hours per assessment, 28 per implementation and 3 per care-plan client each month, all of which shrink as you reuse playbooks. Fixed prices reward that; hourly billing punishes it. Care plans are what make a month predictable.'));
    draw();
  });

  /* ---------------- Module 12: the results meeting */
  S.register('results-meeting', function (body) {
    var M = [
      ['Missed calls reached within 15 minutes', 22, 70, 'up', '%'],
      ['Median quote turnaround', 52, 24, 'down', ' h'],
      ['Receipts processed straight through', 0, 60, 'up', '%'],
      ['Hours a week on the changed tasks', 19, 12, 'down', ' h']
    ];
    var sliders = [
      S.slider({ label: M[0][0] + ' (now)', min: 0, max: 100, value: 74, fmt: function (v) { return v + '%'; }, on: draw }),
      S.slider({ label: M[1][0] + ' (now)', min: 4, max: 72, value: 20, fmt: function (v) { return v + ' h'; }, on: draw }),
      S.slider({ label: M[2][0] + ' (now)', min: 0, max: 100, value: 41, fmt: function (v) { return v + '%'; }, on: draw }),
      S.slider({ label: M[3][0] + ' (now)', min: 4, max: 25, value: 15, fmt: function (v) { return v + ' h'; }, on: draw })
    ];
    var out = h('div'), summary = h('div', { class: 'sim-panel' });
    function draw() {
      var rows = [], met = [], part = [], missed = [];
      M.forEach(function (m, i) {
        var now = sliders[i].value, base = m[1], target = m[2], better = m[3] === 'up' ? now - base : base - now, need = m[3] === 'up' ? target - base : base - target;
        var frac = need ? better / need : 0, verdict = frac >= 1 ? 'met' : frac >= 0.5 ? 'partly met' : frac > 0 ? 'moved, well short' : 'not moved';
        (frac >= 1 ? met : frac > 0 ? part : missed).push(m[0].toLowerCase());
        rows.push([m[0], base + m[4], target + m[4], now + m[4], h('span', { class: frac >= 1 ? 'ok' : frac >= 0.5 ? '' : 'bad' }, verdict)]);
      });
      out.replaceChildren(table(['Number', 'Baseline', 'Target', 'Day 30', 'Verdict'], rows));
      var text = [];
      if (missed.length) text.push('Not moved: ' + missed.join('; ') + '. We\'ll explain why first and propose a fix or switching it off.');
      if (part.length) text.push('Moved but short of target: ' + part.join('; ') + '.');
      if (met.length) text.push('Met: ' + met.join('; ') + '.');
      summary.replaceChildren(h('p', { class: 'sim-ptitle' }, 'Summary for Dana'), h('p', null, text.join(' ')));
    }
    body.append(sliders[0].el, sliders[1].el, sliders[2].el, sliders[3].el, out, summary,
      note('The summary always leads with what didn\'t move. Try making the receipts number miss its target and read how the report changes.'));
    draw();
  });
})();
