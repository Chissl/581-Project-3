// session.svelte.js
// Description: Who's logged in and which household they're in, shared by every page.
// Outputs: `session` reactive object plus load/login/register/logout helpers
// Authors: Group 12 (Will Godderz et al.)
// Created: 2026-11-30
import { api, ApiError, onUnauthorized } from './api.js';

export const session = $state({
	loaded: false,
	user: null,
	household: null, // { id, name, join_code, members: [{ id, name, email }] }
	expired: false // true after being logged out because the session ran out
});

onUnauthorized(() => {
	if (!session.user) return;
	session.user = null;
	session.household = null;
	session.expired = true;
});

export async function loadSession() {
	try {
		const { user } = await api.get('/auth/me');
		const { household } = await api.get('/households/me');
		session.user = user;
		session.household = household;
	} catch (err) {
		// a 401 just means nobody is logged in; anything else is a real problem
		if (!(err instanceof ApiError) || err.status !== 401) throw err;
		session.user = null;
		session.household = null;
	} finally {
		session.loaded = true;
	}
}

export async function login(email, password) {
	await api.post('/auth/login', { email, password });
	session.expired = false;
	await loadSession();
}

export async function register(name, email, password) {
	await api.post('/auth/register', { name, email, password });
	await loadSession();
}

export async function logout() {
	await api.post('/auth/logout');
	session.user = null;
	session.household = null;
}

export function setHousehold(household) {
	session.household = household;
}

export const firstName = (name = '') => name.split(' ')[0];
