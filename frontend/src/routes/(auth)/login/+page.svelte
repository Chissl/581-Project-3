<!--
  login/+page.svelte
  Description: Log in with email and password.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import Button from '#lib/components/Button.svelte';
	import Input from '#lib/components/Input.svelte';
	import Notice from '#lib/components/Notice.svelte';
	import { login, session } from '#lib/session.svelte.js';

	let email = $state('');
	let password = $state('');
	let errors = $state({});
	let formError = $state('');
	let busy = $state(false);

	async function submit(e) {
		e.preventDefault();
		errors = {};
		formError = '';
		if (!email.trim()) errors.email = 'Enter your email';
		if (!password) errors.password = 'Enter your password';
		if (Object.keys(errors).length) return;

		busy = true;
		try {
			await login(email, password); // layout redirects once the session updates
		} catch (err) {
			if (err.field) errors[err.field] = err.message;
			else formError = err.message;
		} finally {
			busy = false;
		}
	}
</script>

<svelte:head><title>Log in · Roommate Manager</title></svelte:head>

<h1 class="auth-title spot-text" data-spot data-text="Log in">Log in</h1>
<p class="auth-sub">Pick up where your house left off.</p>

{#if session.expired}
	<div class="expired"><Notice tone="info">You were logged out because your session ended. Log in again to keep going.</Notice></div>
{/if}

<form class="auth-form" onsubmit={submit} novalidate>
	<Input label="Email" type="email" autocomplete="email" bind:value={email} error={errors.email} />
	<Input
		label="Password"
		type="password"
		autocomplete="current-password"
		bind:value={password}
		error={errors.password}
	/>
	{#if formError}<Notice>{formError}</Notice>{/if}
	<Button type="submit" disabled={busy} data-spot>{busy ? 'Logging in…' : 'Log in'}</Button>
</form>

<p class="auth-switch">New here? <a href="/register">Create an account</a></p>

<style>
	.expired {
		margin: calc(var(--sp-4) * -1) 0 var(--sp-6);
	}
</style>
