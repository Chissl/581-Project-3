<!--
  register/+page.svelte
  Description: Create an account with name, email and password.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import Button from '#lib/components/Button.svelte';
	import Input from '#lib/components/Input.svelte';
	import Notice from '#lib/components/Notice.svelte';
	import { register } from '#lib/session.svelte.js';

	let name = $state('');
	let email = $state('');
	let password = $state('');
	let errors = $state({});
	let formError = $state('');
	let busy = $state(false);

	async function submit(e) {
		e.preventDefault();
		errors = {};
		formError = '';
		if (!name.trim()) errors.name = 'Enter your name';
		if (!/^\S+@\S+\.\S+$/.test(email.trim())) errors.email = 'Enter a valid email address';
		if (password.length < 8) errors.password = 'Password needs at least 8 characters';
		if (Object.keys(errors).length) return;

		busy = true;
		try {
			await register(name, email, password);
		} catch (err) {
			if (err.field) errors[err.field] = err.message;
			else formError = err.message;
		} finally {
			busy = false;
		}
	}
</script>

<svelte:head><title>Create account · Roommate Manager</title></svelte:head>

<h1 class="auth-title spot-text" data-spot data-text="Create your account">Create your account</h1>
<p class="auth-sub">Then start a household or join your roommates'.</p>

<form class="auth-form" onsubmit={submit} novalidate>
	<Input label="Your name" autocomplete="name" bind:value={name} error={errors.name} />
	<Input label="Email" type="email" autocomplete="email" bind:value={email} error={errors.email} />
	<Input
		label="Password"
		type="password"
		autocomplete="new-password"
		hint="At least 8 characters"
		bind:value={password}
		error={errors.password}
	/>
	{#if formError}<Notice>{formError}</Notice>{/if}
	<Button type="submit" disabled={busy} data-spot>{busy ? 'Creating account…' : 'Create account'}</Button>
</form>

<p class="auth-switch">Already have an account? <a href="/login">Log in</a></p>
