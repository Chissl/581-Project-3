<!--
  Select.svelte
  Description: Labeled native <select>, styled to match Input.
  Inputs: label, value (bindable), options [{ value, label }], error
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { ChevronDown } from '@lucide/svelte';

	let { label, value = $bindable(), options = [], error = '', ...rest } = $props();
	const selectId = `sel-${Math.random().toString(36).slice(2, 8)}`;
</script>

<div class="field">
	<label for={selectId}>{label}</label>
	<div class="wrap">
		<select id={selectId} bind:value class:invalid={!!error} aria-invalid={!!error} {...rest}>
			{#each options as opt (opt.value)}
				<option value={opt.value}>{opt.label}</option>
			{/each}
		</select>
		<ChevronDown size={16} aria-hidden="true" />
	</div>
	{#if error}<p class="msg">{error}</p>{/if}
</div>

<style>
	.field {
		display: grid;
		gap: 6px;
		align-content: start; /* keep inputs lined up when a neighbor shows a hint */
	}
	label {
		font-size: var(--text-sm);
		font-weight: 550;
	}
	.wrap {
		position: relative;
	}
	.wrap :global(svg) {
		position: absolute;
		right: 14px;
		top: 50%;
		transform: translateY(-50%);
		pointer-events: none;
		color: var(--ink-muted);
	}
	select {
		width: 100%;
		height: 46px;
		padding: 0 40px 0 var(--sp-4);
		appearance: none;
		border: 1px solid var(--line);
		border-radius: var(--r-sm);
		background: var(--surface-sunk);
		cursor: pointer;
	}
	select:hover {
		border-color: var(--line-strong);
	}
	select:focus-visible {
		border-color: var(--lime);
	}
	select.invalid {
		border-color: var(--owe);
	}
	.msg {
		font-size: var(--text-xs);
		color: var(--owe);
	}
</style>
