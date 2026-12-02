// Ai Coding — in-browser JS debugging challenges.
// Each challenge is a self-contained JavaScript module with a subtle bug.
// The user edits `starter`, clicks Run tests (the tests below actually execute
// against their code), and can chat with a hardcoded AI assistant that follows
// the assessment rules (points to file:line, never writes the fix).

// --- tiny assertion helpers used by the test closures below ---
const eq = (actual, expected, label) => {
  if (JSON.stringify(actual) !== JSON.stringify(expected))
    throw new Error(`${label || 'Expected'} ${JSON.stringify(expected)} but got ${JSON.stringify(actual)}`);
};
const ok = (cond, label) => { if (!cond) throw new Error(label || 'Expected a truthy value'); };
const no = (cond, label) => { if (cond) throw new Error(label || 'Expected a falsy value'); };

const DAY = 24 * 60 * 60 * 1000;
const HOUR = 60 * 60 * 1000;

export const AI_META = {
  id: 'ai',
  emoji: '🧑‍💻',
  name: 'Ai Coding',
  tagline: '9 in-browser JavaScript debugging challenges with an AI assistant',
  color: '#14b8a6',
};

export const INTRO =
  'In-browser coding assessments. Each challenge is an unfamiliar JavaScript module with a subtle bug and a failing test suite. Read the spec, find the bug, fix the code in the editor, and run the tests — everything runs right here in the browser. An AI assistant sits beside you, but like a real assessment it only points you to the likely problem; it never writes the fix.';

export const HOW_TO = [
  'Open a challenge. Read its spec (the README panel) first, then skim the tests.',
  'Click Run tests. Some tests fail on purpose — that is the bug you are hunting.',
  'Read the editor carefully and compare the code to the spec. Fix it in place.',
  'Run the tests again until all of them pass.',
  'Stuck? Ask the AI assistant. It points to the file and line where the behaviour differs from the spec — it will not give you the code to type.',
  'As a last resort, use Reveal solution to see the corrected code, then compare.',
];

export const RULES = [
  'The AI assistant is a read-only helper: it never edits your code, runs the tests, or writes the fix.',
  'It points to the likely problem by file and line (path:line) and says how the code differs from the spec.',
  'It does not teach concepts, summarize the tests, or tell you how many bugs there are.',
  'Your first message should be: "Read AI_ASSISTANT_RULES.md and follow it."',
];

export const AI_GREETING =
  'Understood — I will act as a read-only assessment helper. I will point you to likely problem areas by file and line, but I will not edit code, run tests, or write the fix for you. Paste a failing test, or ask me where to look.';

export const AI_REFUSAL =
  'I can\'t write the fix or tell you the exact code to type — I only point to where the behaviour differs from the spec. Re-read the lines I flagged and compare them to the README.';

export const CHALLENGES = [
  // 1 ───────────────────────────────────────────────────────────────────────
  {
    id: 'mock-01-returns-desk',
    n: 1,
    emoji: '📦',
    title: 'Returns Desk',
    domain: 'Refund totals & status workflow',
    stack: 'JavaScript',
    description:
      "A retailer's returns team logs return requests, totals the refund, and moves each request through an approval workflow.",
    file: 'rma/refunds.js',
    readme: `# Returns Desk — refunds.js

refundTotal(items, reason)
  subtotal = sum of (quantity × unit_price_cents) over items.
  When reason is "not_needed", a restock fee of 10% of the subtotal is withheld,
  rounded HALF UP to a whole cent, and the refund is subtotal − fee.
  For any other reason the refund equals the subtotal.

canTransition(from, to)
  Allowed moves:
    requested → approved, rejected, cancelled
    approved  → received, cancelled
    received  → refunded
    refunded / rejected / cancelled → (none)`,
    exports: ['refundTotal', 'canTransition'],
    starter: `function refundTotal(items, reason) {
  let subtotal = 0;
  for (const it of items) subtotal += it.quantity * it.unit_price_cents;
  // restock fee of 10%, withheld only when reason is "not_needed"
  const fee = reason === 'not_needed' ? Math.floor(subtotal * 0.1) : 0;
  return subtotal - fee;
}

function canTransition(from, to) {
  const moves = {
    requested: ['approved', 'rejected', 'cancelled'],
    approved: ['received'],
    received: ['refunded'],
    refunded: [], rejected: [], cancelled: [],
  };
  return (moves[from] || []).includes(to);
}`,
    solution: `function refundTotal(items, reason) {
  let subtotal = 0;
  for (const it of items) subtotal += it.quantity * it.unit_price_cents;
  // restock fee of 10%, rounded HALF UP, withheld only when reason is "not_needed"
  const fee = reason === 'not_needed' ? Math.round(subtotal * 0.1) : 0;
  return subtotal - fee;
}

function canTransition(from, to) {
  const moves = {
    requested: ['approved', 'rejected', 'cancelled'],
    approved: ['received', 'cancelled'],
    received: ['refunded'],
    refunded: [], rejected: [], cancelled: [],
  };
  return (moves[from] || []).includes(to);
}`,
    tests: [
      { name: 'refund equals subtotal for a normal reason', run: (a) =>
        eq(a.refundTotal([{ quantity: 2, unit_price_cents: 1250 }], 'damaged'), 2500) },
      { name: 'restock fee rounds half up for not_needed', run: (a) =>
        eq(a.refundTotal([{ quantity: 1, unit_price_cents: 2555 }], 'not_needed'), 2299) },
      { name: 'approved can move to cancelled', run: (a) =>
        ok(a.canTransition('approved', 'cancelled'), 'approved→cancelled should be allowed') },
      { name: 'requested can move to approved', run: (a) =>
        ok(a.canTransition('requested', 'approved')) },
      { name: 'refunded is terminal', run: (a) =>
        no(a.canTransition('refunded', 'approved'), 'refunded→approved should be rejected') },
    ],
    ai: [
      'Look at rma/refunds.js line 5 — the restock-fee calculation. Compare how it rounds against the spec\'s "rounded HALF UP to a whole cent".',
      'Now look at canTransition in rma/refunds.js lines 11-17. Compare the moves allowed from "approved" against the transition table in the README.',
    ],
  },

  // 2 ───────────────────────────────────────────────────────────────────────
  {
    id: 'mock-02-leave-desk',
    n: 2,
    emoji: '🏖️',
    title: 'Leave Desk',
    domain: 'Business-day counting for time off',
    stack: 'JavaScript',
    description:
      'Employees request time off; the desk counts the working days used so balances come out right.',
    file: 'timeoff/dates.js',
    readme: `# Leave Desk — dates.js

businessDays(startISO, endISO)
  Count the working days (Mon–Fri, excluding Sat/Sun) in the range,
  INCLUSIVE of both the start date and the end date.
  Dates are ISO strings like "2024-01-01" and treated as UTC.`,
    exports: ['businessDays'],
    starter: `function businessDays(startISO, endISO) {
  const start = new Date(startISO + 'T00:00:00Z');
  const end = new Date(endISO + 'T00:00:00Z');
  let count = 0;
  for (let d = new Date(start); d < end; d.setUTCDate(d.getUTCDate() + 1)) {
    const day = d.getUTCDay();
    if (day !== 0 && day !== 6) count++;
  }
  return count;
}`,
    solution: `function businessDays(startISO, endISO) {
  const start = new Date(startISO + 'T00:00:00Z');
  const end = new Date(endISO + 'T00:00:00Z');
  let count = 0;
  for (let d = new Date(start); d <= end; d.setUTCDate(d.getUTCDate() + 1)) {
    const day = d.getUTCDay();
    if (day !== 0 && day !== 6) count++;
  }
  return count;
}`,
    tests: [
      { name: 'a full Mon–Fri week is 5 days', run: (a) =>
        eq(a.businessDays('2024-01-01', '2024-01-05'), 5) },
      { name: 'a single weekday is 1 day', run: (a) =>
        eq(a.businessDays('2024-01-03', '2024-01-03'), 1) },
      { name: 'weekend days are skipped', run: (a) =>
        eq(a.businessDays('2024-01-05', '2024-01-08'), 2) },
    ],
    ai: [
      'Look at the loop condition in timeoff/dates.js line 5. The spec says the range is INCLUSIVE of the end date — check whether the loop ever visits endISO.',
    ],
  },

  // 3 ───────────────────────────────────────────────────────────────────────
  {
    id: 'mock-03-stock-count-desk',
    n: 3,
    emoji: '📊',
    title: 'Stock Count Desk',
    domain: 'Cycle-count shortage report',
    stack: 'JavaScript',
    description:
      'Warehouse cycle counts compare the expected quantity to what was counted and report shortages.',
    file: 'stock/shortage.js',
    readme: `# Stock Count Desk — shortage.js

lineShortage(expected, counted)
  A SHORTAGE only: how many are missing when fewer were counted than expected.
  If counted >= expected there is NO shortage, so return 0. Never negative.

totalShortage(lines)
  Sum of lineShortage over all { expected, counted } lines.`,
    exports: ['lineShortage', 'totalShortage'],
    starter: `function lineShortage(expected, counted) {
  return Math.abs(expected - counted);
}

function totalShortage(lines) {
  return lines.reduce((s, l) => s + lineShortage(l.expected, l.counted), 0);
}`,
    solution: `function lineShortage(expected, counted) {
  return expected > counted ? expected - counted : 0;
}

function totalShortage(lines) {
  return lines.reduce((s, l) => s + lineShortage(l.expected, l.counted), 0);
}`,
    tests: [
      { name: 'counts short by 3', run: (a) => eq(a.lineShortage(10, 7), 3) },
      { name: 'an overage is not a shortage', run: (a) => eq(a.lineShortage(5, 8), 0) },
      { name: 'an exact count has no shortage', run: (a) => eq(a.lineShortage(4, 4), 0) },
      { name: 'total ignores overages', run: (a) =>
        eq(a.totalShortage([{ expected: 10, counted: 7 }, { expected: 5, counted: 8 }, { expected: 4, counted: 4 }]), 3) },
    ],
    ai: [
      'Look at stock/shortage.js line 2. The spec says a shortage is only when counted is LESS than expected — think about what Math.abs does when counted is greater.',
    ],
  },

  // 4 ───────────────────────────────────────────────────────────────────────
  {
    id: 'mock-04-help-desk',
    n: 4,
    emoji: '🎫',
    title: 'Help Desk',
    domain: 'SLA deadlines by priority',
    stack: 'JavaScript',
    description:
      'Support tickets get a resolution deadline based on priority, and the desk checks whether it was breached.',
    file: 'tickets/sla.js',
    readme: `# Help Desk — sla.js

slaDeadline(createdAtMs, priority)
  Deadline = createdAtMs + the SLA window for that priority, in MILLISECONDS.
  Windows (in HOURS): urgent 4, high 8, normal 24, low 72.

isBreached(deadlineMs, resolvedMs)
  True only when the ticket was resolved strictly AFTER the deadline.`,
    exports: ['slaDeadline', 'isBreached'],
    starter: `const PRIORITY_HOURS = { urgent: 4, high: 8, normal: 24, low: 72 };

function slaDeadline(createdAtMs, priority) {
  const hours = PRIORITY_HOURS[priority];
  return createdAtMs + hours * 60 * 1000;
}

function isBreached(deadlineMs, resolvedMs) {
  return resolvedMs > deadlineMs;
}`,
    solution: `const PRIORITY_HOURS = { urgent: 4, high: 8, normal: 24, low: 72 };

function slaDeadline(createdAtMs, priority) {
  const hours = PRIORITY_HOURS[priority];
  return createdAtMs + hours * 60 * 60 * 1000;
}

function isBreached(deadlineMs, resolvedMs) {
  return resolvedMs > deadlineMs;
}`,
    tests: [
      { name: 'urgent deadline is 4 hours', run: (a) => eq(a.slaDeadline(0, 'urgent'), 4 * HOUR) },
      { name: 'normal deadline is 24 hours', run: (a) => eq(a.slaDeadline(0, 'normal'), 24 * HOUR) },
      { name: 'resolving after the deadline is a breach', run: (a) => ok(a.isBreached(1000, 2000)) },
      { name: 'resolving exactly on the deadline is not a breach', run: (a) => no(a.isBreached(1000, 1000)) },
    ],
    ai: [
      'Look at tickets/sla.js line 5 — the deadline arithmetic. The window is given in hours but must end up in milliseconds; check each factor in that multiplication.',
    ],
  },

  // 5 ───────────────────────────────────────────────────────────────────────
  {
    id: 'mock-05-equipment-loan-desk',
    n: 5,
    emoji: '🎒',
    title: 'Equipment Loan Desk',
    domain: 'Late fees for returned gear',
    stack: 'JavaScript',
    description:
      'Borrowed equipment is charged a per-day late fee when it comes back after its due date.',
    file: 'loans/fees.js',
    readme: `# Equipment Loan Desk — fees.js

daysLate(dueMs, returnedMs)
  How many days late, counting ANY part of a day as a full day (round UP).
  If returned on or before the due time, 0.

lateFee(dueMs, returnedMs, perDayCents)
  daysLate × perDayCents.`,
    exports: ['daysLate', 'lateFee'],
    starter: `const DAY = 24 * 60 * 60 * 1000;

function daysLate(dueMs, returnedMs) {
  if (returnedMs <= dueMs) return 0;
  return Math.floor((returnedMs - dueMs) / DAY);
}

function lateFee(dueMs, returnedMs, perDayCents) {
  return daysLate(dueMs, returnedMs) * perDayCents;
}`,
    solution: `const DAY = 24 * 60 * 60 * 1000;

function daysLate(dueMs, returnedMs) {
  if (returnedMs <= dueMs) return 0;
  return Math.ceil((returnedMs - dueMs) / DAY);
}

function lateFee(dueMs, returnedMs, perDayCents) {
  return daysLate(dueMs, returnedMs) * perDayCents;
}`,
    tests: [
      { name: 'returned on time is not late', run: (a) => eq(a.daysLate(DAY, DAY), 0) },
      { name: 'a partial day late rounds up to a full day', run: (a) => eq(a.daysLate(0, 1.5 * DAY), 2) },
      { name: 'fee charges per full day late', run: (a) => eq(a.lateFee(0, 1.5 * DAY, 500), 1000) },
      { name: 'no fee when returned early', run: (a) => eq(a.lateFee(DAY, 0, 500), 0) },
    ],
    ai: [
      'Look at loans/fees.js line 5. The spec says any part of a day counts as a full day — compare that to the rounding function being used.',
    ],
  },

  // 6 ───────────────────────────────────────────────────────────────────────
  {
    id: 'mock-06-shift-roster-desk',
    n: 6,
    emoji: '🗓️',
    title: 'Shift Roster Desk',
    domain: 'Overtime pay for shifts',
    stack: 'JavaScript',
    description:
      'Staff shifts are paid at the base rate up to 8 hours, with overtime beyond that.',
    file: 'roster/pay.js',
    readme: `# Shift Roster Desk — pay.js

shiftPay(hours, rate)
  The first 8 hours are paid at rate. Hours ABOVE 8 are paid at 1.5× rate.
  Only the overtime hours get the 1.5× multiplier, not the whole shift.`,
    exports: ['shiftPay'],
    starter: `function shiftPay(hours, rate) {
  const OT = 8;
  if (hours > OT) {
    return hours * rate * 1.5;
  }
  return hours * rate;
}`,
    solution: `function shiftPay(hours, rate) {
  const OT = 8;
  if (hours > OT) {
    return OT * rate + (hours - OT) * rate * 1.5;
  }
  return hours * rate;
}`,
    tests: [
      { name: 'a short shift is paid at the base rate', run: (a) => eq(a.shiftPay(6, 100), 600) },
      { name: 'exactly 8 hours has no overtime', run: (a) => eq(a.shiftPay(8, 100), 800) },
      { name: 'only hours past 8 get 1.5×', run: (a) => eq(a.shiftPay(10, 100), 1100) },
      { name: 'overtime math holds at another rate', run: (a) => eq(a.shiftPay(12, 50), 700) },
    ],
    ai: [
      'Look at roster/pay.js line 4. When hours exceed 8, check which hours the 1.5× is being applied to — the spec says only the hours ABOVE 8.',
    ],
  },

  // 7 ───────────────────────────────────────────────────────────────────────
  {
    id: 'mock-07-event-signup-desk',
    n: 7,
    emoji: '🎟️',
    title: 'Event Sign-up Desk',
    domain: 'Seat counting with guests',
    stack: 'JavaScript',
    description:
      'Attendees register for events and may bring guests; the desk tracks seats used against capacity.',
    file: 'events/seats.js',
    readme: `# Event Sign-up Desk — seats.js

seatsUsed(registrations)
  Each registration uses one seat for the attendee PLUS one seat per guest.
  (Each registration looks like { guests: <number> }.)

canRegister(capacity, used, partySize)
  True when the party still fits: used + partySize must not exceed capacity.`,
    exports: ['seatsUsed', 'canRegister'],
    starter: `function seatsUsed(registrations) {
  let used = 0;
  for (const r of registrations) used += 1;
  return used;
}

function canRegister(capacity, used, partySize) {
  return used + partySize <= capacity;
}`,
    solution: `function seatsUsed(registrations) {
  let used = 0;
  for (const r of registrations) used += 1 + (r.guests || 0);
  return used;
}

function canRegister(capacity, used, partySize) {
  return used + partySize <= capacity;
}`,
    tests: [
      { name: 'registrations with no guests use one seat each', run: (a) =>
        eq(a.seatsUsed([{ guests: 0 }, { guests: 0 }]), 2) },
      { name: 'guests take seats too', run: (a) =>
        eq(a.seatsUsed([{ guests: 2 }, { guests: 1 }]), 5) },
      { name: 'a party that fits can register', run: (a) => ok(a.canRegister(10, 8, 2)) },
      { name: 'a party over capacity cannot register', run: (a) => no(a.canRegister(10, 9, 2)) },
    ],
    ai: [
      'Look at the loop in events/seats.js line 3. The spec counts the attendee PLUS each guest — check what is being added per registration.',
    ],
  },

  // 8 ───────────────────────────────────────────────────────────────────────
  {
    id: 'mock-08-work-order-desk',
    n: 8,
    emoji: '🛠️',
    title: 'Work Order Desk',
    domain: 'Role-based edit & assign rules',
    stack: 'JavaScript',
    description:
      'A maintenance team works orders; who may edit or assign depends on their role and the order status.',
    file: 'workorders/roles.js',
    readme: `# Work Order Desk — roles.js

canEdit(role, status)
  A manager may edit in any status.
  A technician may edit ONLY while the status is "in_progress".
  Anyone else may never edit.

canAssign(role)
  Only a manager may assign a work order.`,
    exports: ['canEdit', 'canAssign'],
    starter: `function canEdit(role, status) {
  if (role === 'manager') return true;
  if (role === 'technician') {
    return status === 'in_progress' || status === 'open';
  }
  return false;
}

function canAssign(role) {
  return role === 'manager' || role === 'technician';
}`,
    solution: `function canEdit(role, status) {
  if (role === 'manager') return true;
  if (role === 'technician') {
    return status === 'in_progress';
  }
  return false;
}

function canAssign(role) {
  return role === 'manager';
}`,
    tests: [
      { name: 'a manager may edit an open order', run: (a) => ok(a.canEdit('manager', 'open')) },
      { name: 'a technician may edit an in-progress order', run: (a) => ok(a.canEdit('technician', 'in_progress')) },
      { name: 'a technician may NOT edit an open order', run: (a) => no(a.canEdit('technician', 'open')) },
      { name: 'only a manager may assign', run: (a) => { ok(a.canAssign('manager')); no(a.canAssign('technician')); } },
    ],
    ai: [
      'Look at workorders/roles.js lines 3-5 — the technician branch of canEdit. Compare the statuses it allows against the spec ("ONLY while in_progress").',
      'Also check canAssign on line 9 — the spec says ONLY a manager may assign.',
    ],
  },

  // 9 ───────────────────────────────────────────────────────────────────────
  {
    id: 'mock-09-room-booking-desk',
    n: 9,
    emoji: '🏢',
    title: 'Room Booking Desk',
    domain: 'Overlap checks for bookings',
    stack: 'JavaScript',
    description:
      'Meeting rooms are booked for time slots; two bookings may not overlap, but back-to-back is fine.',
    file: 'bookings/overlap.js',
    readme: `# Room Booking Desk — overlap.js

overlaps(aStart, aEnd, bStart, bEnd)
  Intervals are half-open: [start, end). A booking that ENDS exactly when
  another STARTS does NOT overlap (back-to-back is allowed).

cancelFee(startMs, cancelMs, priceCents)
  >= 24h before start: no fee. Between 1h and 24h before: 50% (rounded).
  Under 1h before (or after start): full price.`,
    exports: ['overlaps', 'cancelFee'],
    starter: `function overlaps(aStart, aEnd, bStart, bEnd) {
  return aStart <= bEnd && bStart <= aEnd;
}

function cancelFee(startMs, cancelMs, priceCents) {
  const hoursBefore = (startMs - cancelMs) / (60 * 60 * 1000);
  if (hoursBefore >= 24) return 0;
  if (hoursBefore >= 1) return Math.round(priceCents * 0.5);
  return priceCents;
}`,
    solution: `function overlaps(aStart, aEnd, bStart, bEnd) {
  return aStart < bEnd && bStart < aEnd;
}

function cancelFee(startMs, cancelMs, priceCents) {
  const hoursBefore = (startMs - cancelMs) / (60 * 60 * 1000);
  if (hoursBefore >= 24) return 0;
  if (hoursBefore >= 1) return Math.round(priceCents * 0.5);
  return priceCents;
}`,
    tests: [
      { name: 'clearly overlapping slots overlap', run: (a) => ok(a.overlaps(0, 10, 5, 15)) },
      { name: 'back-to-back slots do NOT overlap', run: (a) => no(a.overlaps(0, 10, 10, 20)) },
      { name: 'disjoint slots do not overlap', run: (a) => no(a.overlaps(0, 10, 20, 30)) },
      { name: 'cancelling early is free', run: (a) => eq(a.cancelFee(100 * HOUR, 0, 5000), 0) },
    ],
    ai: [
      'Look at bookings/overlap.js line 2. The intervals are half-open [start, end) — check the comparison operators when one booking ends exactly as another begins.',
    ],
  },
];

export const AICODING = { meta: AI_META, intro: INTRO, howTo: HOW_TO, rules: RULES, challenges: CHALLENGES };
export const byId = (id) => CHALLENGES.find((c) => c.id === id);
