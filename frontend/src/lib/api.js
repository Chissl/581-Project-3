// api.js
// Description: Tiny wrapper around fetch for our /api. Sends JSON, includes the
//              session cookie, and throws ApiError with the server's message.
// Inputs: path like '/auth/login', optional body
// Outputs: parsed JSON response
// Authors: Group 12 (Will Godderz et al.)
// Created: 2026-11-30

export class ApiError extends Error {
	constructor(message, status, field) {
		super(message);
		this.status = status;
		this.field = field; // which input the message belongs under, if any
	}
}

// session.svelte.js registers this so an expired login sends you back to /login
let unauthorizedHandler = null;
export function onUnauthorized(fn) {
	unauthorizedHandler = fn;
}

async function request(method, path, body) {
	let res;
	try {
		res = await fetch(`/api${path}`, {
			method,
			credentials: 'same-origin',
			headers: body ? { 'Content-Type': 'application/json' } : undefined,
			body: body ? JSON.stringify(body) : undefined
		});
	} catch {
		throw new ApiError("Can't reach the server. Check your connection and try again.", 0);
	}

	const data = await res.json().catch(() => ({}));
	if (!res.ok) {
		// a 401 outside the login flow means the session ran out mid-use
		if (res.status === 401 && !path.startsWith('/auth/')) unauthorizedHandler?.();
		throw new ApiError(data.error ?? 'Something went wrong. Try again.', res.status, data.field);
	}
	return data;
}

export const api = {
	get: (path) => request('GET', path),
	post: (path, body = {}) => request('POST', path, body),
	put: (path, body = {}) => request('PUT', path, body),
	del: (path) => request('DELETE', path)
};
