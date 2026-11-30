<!--
  Toast.svelte
  Description: Short confirmation that slides up from the bottom, e.g. "Expense added".
  Inputs: message (bindable; set it to show, clears itself after a few seconds)
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { CircleCheck } from '@lucide/svelte';

	let { message = $bindable('') } = $props();

	$effect(() => {
		if (!message) return;
		const t = setTimeout(() => (message = ''), 2600);
		return () => clearTimeout(t);
	});
</script>

<div class="region" role="status" aria-live="polite">
	{#if message}
		{#key message}
			<div class="toast">
				<CircleCheck size={18} aria-hidden="true" />
				{message}
			</div>
		{/key}
	{/if}
</div>

<style>
	.region {
		position: fixed;
		left: 50%;
		bottom: 28px;
		transform: translateX(-50%);
		z-index: 50;
		pointer-events: none;
	}
	.toast {
		display: flex;
		align-items: center;
		gap: var(--sp-2);
		padding: var(--sp-3) var(--sp-5);
		border-radius: var(--r-md);
		background: var(--surface-sunk);
		color: var(--ink);
		font-weight: 600;
		font-size: var(--text-sm);
		white-space: nowrap;
		box-shadow: var(--shadow-overlay);
		animation: up 220ms var(--ease);
	}
	.toast :global(svg) {
		color: var(--lime);
	}
	@keyframes up {
		from {
			opacity: 0;
			transform: translateY(10px);
		}
	}
	@media (max-width: 760px) {
		.region {
			bottom: 96px; /* clear the tab bar */
		}
	}
</style>
