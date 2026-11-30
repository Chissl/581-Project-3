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
