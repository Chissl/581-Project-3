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
