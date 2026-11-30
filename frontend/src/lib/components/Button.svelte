<!--
  Button.svelte
  Description: The one button used across the app. Renders an <a> when given href.
  Inputs: variant ('primary' | 'secondary' | 'ghost' | 'danger'), size ('md' | 'sm'),
          icon (lucide component), href, disabled, type, onclick, children
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	let {
		variant = 'primary',
		size = 'md',
		icon: Icon = null,
		href = null,
		type = 'button',
		disabled = false,
		children,
		...rest
	} = $props();
</script>

{#if href}
	<a {href} class="btn {variant} {size}" {...rest}>
		{#if Icon}<Icon size={size === 'sm' ? 16 : 18} strokeWidth={2} aria-hidden="true" />{/if}
		{@render children?.()}
	</a>
{:else}
	<button {type} {disabled} class="btn {variant} {size}" {...rest}>
		{#if Icon}<Icon size={size === 'sm' ? 16 : 18} strokeWidth={2} aria-hidden="true" />{/if}
		{@render children?.()}
	</button>
{/if}

<style>
	.btn {
		display: inline-flex;
		align-items: center;
		justify-content: center;
		gap: var(--sp-2);
		height: 44px;
		padding: 0 var(--sp-5);
		border: 1px solid transparent;
		border-radius: var(--r-sm);
		font-weight: 600;
		font-size: var(--text-sm);
		text-decoration: none;
		white-space: nowrap;
		cursor: pointer;
		transition:
			transform 120ms var(--ease),
			opacity 120ms var(--ease);
	}
	.sm {
		height: 36px;
		padding: 0 var(--sp-4);
	}
	.btn:active:not(:disabled) {
		transform: scale(0.97);
	}
	.btn:disabled {
		opacity: 0.45;
		cursor: not-allowed;
	}

	.primary {
		background: var(--lime);
		color: var(--on-accent);
	}
	.primary:hover:not(:disabled) {
		background: var(--lime-deep);
	}

	.secondary {
		background: var(--surface-sunk);
		border-color: var(--line-strong);
		color: var(--ink);
	}
	.secondary:hover:not(:disabled) {
		border-color: var(--lime);
	}

	.ghost {
		background: transparent;
		border-color: var(--line-strong);
		color: var(--ink);
	}
	.ghost:hover:not(:disabled) {
		background: var(--surface-sunk);
	}

	.danger {
		background: var(--owe-tint);
		color: var(--owe);
	}
	.danger:hover:not(:disabled) {
		border-color: var(--owe);
	}
</style>
