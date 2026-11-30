<!--
  EmptyState.svelte
  Description: Shown when a list has nothing in it yet. Tells the user what to do next.
  Inputs: icon (lucide component), title, text, children (usually a Button)
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	let { icon: Icon, title, text = '', children } = $props();
</script>

<div class="empty">
	{#if Icon}
		<span class="icon"><Icon size={22} aria-hidden="true" /></span>
	{/if}
	<h3>{title}</h3>
	{#if text}<p>{text}</p>{/if}
	{@render children?.()}
</div>

<style>
	.empty {
		display: grid;
		justify-items: center;
		gap: var(--sp-2);
		padding: var(--sp-10) var(--sp-6);
		text-align: center;
		border: 1.5px dashed var(--line);
		border-radius: var(--r-md);
	}
	.icon {
		display: grid;
		place-items: center;
		width: 48px;
		height: 48px;
		border-radius: 50%;
		background: var(--surface-sunk);
		color: var(--ink-muted);
		margin-bottom: var(--sp-1);
	}
	h3 {
		font-size: var(--text-md);
	}
	p {
		max-width: 32ch;
		color: var(--ink-muted);
		font-size: var(--text-sm);
		margin-bottom: var(--sp-2);
	}
</style>
