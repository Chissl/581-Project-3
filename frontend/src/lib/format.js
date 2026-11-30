// format.js
// Description: Display helpers for money and dates. Money arrives from the API as
//              integer cents and only becomes "$12.50" here, at the edge.
// Authors: Group 12 (Will Godderz et al.)
// Created: 2026-11-30

const usd = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });

/** 1250 -> "$12.50" (always positive; callers decide on +/- wording) */
export const money = (cents) => usd.format(Math.abs(cents) / 100);

/** 1250 -> "12.50" for pre-filling an amount input */
export const centsToInput = (cents) => (cents / 100).toFixed(2);

/** "2026-11-30" -> Date at local noon (avoids timezone off-by-one) */
const toDate = (iso) => new Date(`${String(iso).slice(0, 10)}T12:00`);

export const shortDate = (iso) =>
	toDate(iso).toLocaleDateString('en-US', { month: 'short', day: 'numeric' });

export const monthLabel = (iso) =>
	toDate(iso).toLocaleDateString('en-US', { month: 'long', year: 'numeric' });

/** today as "YYYY-MM-DD" in the user's own timezone */
export function todayISO() {
	const d = new Date();
	const pad = (n) => String(n).padStart(2, '0');
	return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

/** "2026-11-30" + 3 -> "2026-12-03" */
export function addDays(iso, n) {
	const d = toDate(iso);
	d.setDate(d.getDate() + n);
	const pad = (x) => String(x).padStart(2, '0');
	return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

/** Monday of the week containing `iso` */
export function weekStart(iso) {
	const dow = (toDate(iso).getDay() + 6) % 7; // Monday = 0
	return addDays(iso, -dow);
}

/** the 7 days of a week as { iso, dow: 'Mon', day: 30 } */
export function weekDays(startIso) {
	return Array.from({ length: 7 }, (_, i) => {
		const iso = addDays(startIso, i);
		const d = toDate(iso);
		return { iso, dow: d.toLocaleDateString('en-US', { weekday: 'short' }), day: d.getDate() };
	});
}

/** "18:00" or "2026-12-04T18:30" -> "6 pm" / "6:30 pm" */
export function timeLabel(value) {
	const [h, m] = String(value).slice(-5).split(':').map(Number);
	const suffix = h < 12 ? 'am' : 'pm';
	const hour = h % 12 || 12;
	return m ? `${hour}:${String(m).padStart(2, '0')} ${suffix}` : `${hour} ${suffix}`;
}

/** friendly due date for a chore, with a tone for overdue */
export function dueLabel(iso) {
	const today = todayISO();
	const diff = Math.round((toDate(iso) - toDate(today)) / 864e5);
	if (diff < -1) return { text: `${-diff} days overdue`, tone: 'late' };
	if (diff === -1) return { text: 'Due yesterday', tone: 'late' };
	if (diff === 0) return { text: 'Due today', tone: 'soon' };
	if (diff === 1) return { text: 'Due tomorrow', tone: '' };
	if (diff < 7) return { text: `Due ${toDate(iso).toLocaleDateString('en-US', { weekday: 'long' })}`, tone: '' };
	return { text: `Due ${shortDate(iso)}`, tone: '' };
}

export const longDate = (iso) =>
	toDate(iso).toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' });
