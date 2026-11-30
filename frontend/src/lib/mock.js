// mock.js
// Description: Sample household data for the Phase 1 design mock. Gets replaced by
//              real /api calls in later phases, and mirrors what seed.py will create.
// Authors: Group 12 (Will Godderz et al.)
// Created: 2026-11-30

export const me = { id: 1, name: 'Will Godderz' };

export const household = { name: '1420 Ohio St.', joinCode: 'OHIO-7KQ2' };

export const roommates = [
	{ id: 1, name: 'Will Godderz' },
	{ id: 2, name: 'Jaydee Brown' },
	{ id: 3, name: 'Ethan Gao' },
	{ id: 4, name: 'Lea Syed' }
];

// positive = they owe me, negative = I owe them (cents)
export const balances = [
	{ userId: 2, cents: 3000 },
	{ userId: 3, cents: -1250 },
	{ userId: 4, cents: 2460 }
];

// week of Mon Nov 30 2026
export const week = [
	{ date: '2026-11-30', dow: 'Mon', day: 30 },
	{ date: '2026-12-01', dow: 'Tue', day: 1 },
	{ date: '2026-12-02', dow: 'Wed', day: 2 },
	{ date: '2026-12-03', dow: 'Thu', day: 3 },
	{ date: '2026-12-04', dow: 'Fri', day: 4 },
	{ date: '2026-12-05', dow: 'Sat', day: 5 },
	{ date: '2026-12-06', dow: 'Sun', day: 6 }
];

export const today = '2026-11-30';

export const chores = [
	{ id: 1, title: 'Take out trash', assigneeId: 2, due: '2026-11-30', done: true },
	{ id: 2, title: 'Clean bathroom', assigneeId: 1, due: '2026-12-01', done: false },
	{ id: 3, title: 'Vacuum living room', assigneeId: 4, due: '2026-12-03', done: false },
	{ id: 4, title: 'Wipe down kitchen', assigneeId: 3, due: '2026-12-05', done: false },
	{ id: 5, title: 'Recycling to curb', assigneeId: 1, due: '2026-12-06', done: false }
];

export const events = [
	{ id: 1, title: 'Finals quiet hours', kind: 'quiet', date: '2026-12-02', time: '10 pm' },
	{ id: 2, title: "Lea's sister visiting", kind: 'guest', date: '2026-12-04', time: '6 pm' },
	{ id: 3, title: 'End-of-semester party', kind: 'party', date: '2026-12-05', time: '9 pm' }
];

export const groceries = [
	{ id: 1, name: 'Paper towels', bought: false, addedBy: 2 },
	{ id: 2, name: 'Dish soap', bought: false, addedBy: 1 },
	{ id: 3, name: 'Eggs (dozen)', bought: true, addedBy: 3 },
	{ id: 4, name: 'Oat milk', bought: false, addedBy: 4 },
	{ id: 5, name: 'Coffee beans', bought: false, addedBy: 1 }
];

export const recentExpenses = [
	{ id: 1, description: 'December rent', cents: 240000, paidBy: 1, date: '2026-11-28' },
	{ id: 2, description: 'Costco run', cents: 8640, paidBy: 4, date: '2026-11-26' },
	{ id: 3, description: 'Internet (Nov)', cents: 6500, paidBy: 3, date: '2026-11-20' }
];

export const nameOf = (id) => roommates.find((r) => r.id === id)?.name ?? 'Someone';
export const firstName = (id) => nameOf(id).split(' ')[0];

// cents → "$12.50"; the only place money gets formatted
export const money = (cents) =>
	(Math.abs(cents) / 100).toLocaleString('en-US', { style: 'currency', currency: 'USD' });
