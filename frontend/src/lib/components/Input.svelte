<!--
  Input.svelte
  Description: Labeled text input with an optional hint and error message.
  Inputs: label, value (bindable), error, hint, plus any normal <input> attributes
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { untrack } from 'svelte';
	let { label, value = $bindable(''), error = '', hint = '', id, ...rest } = $props();

	const inputId = untrack(() => id) ?? `in-${Math.random().toString(36).slice(2, 8)}`;
</script>

<div class="field">
	<label for={inputId}>{label}</label>
	<input
		id={inputId}
		bind:value
		class:invalid={!!error}
		aria-invalid={!!error}
		aria-describedby={error || hint ? `${inputId}-msg` : undefined}
		{...rest}
	/>
	{#if error}
		<p class="msg error" id="{inputId}-msg">{error}</p>
	{:else if hint}
		<p class="msg" id="{inputId}-msg">{hint}</p>
	{/if}
</div>

<style>
	.field {
		display: grid;
		gap: 6px;
		align-content: start; /* keep inputs lined up when a neighbor shows a hint */
		min-width: 0;
	}
	label {
		font-size: var(--text-sm);
		font-weight: 550;
	}
	input {
		width: 100%;
		min-width: 0;
		height: 46px;
		padding: 0 var(--sp-4);
		border: 1px solid var(--line);
		border-radius: var(--r-sm);
		background: var(--surface-sunk);
		transition: opacity 120ms var(--ease);
	}
	input::placeholder {
		color: var(--ink-faint);
	}
	input:hover {
		border-color: var(--line-strong);
	}
	input:focus-visible {
		border-color: var(--lime);
	}
	input:disabled {
		opacity: 0.5;
	}
	input.invalid {
		border-color: var(--owe);
	}
	.msg {
		font-size: var(--text-xs);
		color: var(--ink-muted);
	}
	.msg.error {
		color: var(--owe);
	}
</style>
