<!--
  Notice.svelte
  Description: Inline message box for form-level errors (or success notes).
  Inputs: tone ('error' | 'info'), children
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { CircleAlert, Info } from '@lucide/svelte';

	let { tone = 'error', children } = $props();
</script>

<div class="notice {tone}" role={tone === 'error' ? 'alert' : 'status'}>
	{#if tone === 'error'}<CircleAlert size={18} aria-hidden="true" />{:else}<Info
			size={18}
			aria-hidden="true"
		/>{/if}
	<p>{@render children?.()}</p>
</div>

<style>
	.notice {
		display: flex;
		gap: var(--sp-3);
		align-items: flex-start;
		padding: var(--sp-3) var(--sp-4);
		border-radius: var(--r-sm);
		font-size: var(--text-sm);
		border-left: 3px solid var(--edge);
	}
	.notice :global(svg) {
		flex: none;
		margin-top: 2px;
	}
	.error {
		--edge: var(--owe);
		background: var(--owe-tint);
		color: var(--owe);
	}
	.info {
		--edge: var(--lavender);
		background: var(--lavender-tint);
		color: var(--lavender-ink);
	}
</style>
