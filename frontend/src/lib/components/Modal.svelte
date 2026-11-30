<!--
  Modal.svelte
  Description: Dialog built on the native <dialog> element, so focus trapping and
               Escape-to-close come for free. Becomes a bottom sheet on phones.
  Inputs: open (bindable), title, children
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { X } from '@lucide/svelte';

	let { open = $bindable(false), title, children } = $props();
	let dialog;

	$effect(() => {
		if (open && !dialog.open) dialog.showModal();
		if (!open && dialog.open) dialog.close();
	});

	// clicking the dimmed backdrop counts as the dialog itself being clicked
	function onBackdrop(e) {
		if (e.target === dialog) open = false;
	}
</script>

<dialog bind:this={dialog} onclose={() => (open = false)} onclick={onBackdrop} aria-label={title}>
	<div class="panel">
		<header>
			<h2>{title}</h2>
			<button class="close" onclick={() => (open = false)} aria-label="Close">
				<X size={18} />
			</button>
		</header>
		{@render children?.()}
	</div>
</dialog>

<style>
	dialog {
		width: min(480px, calc(100vw - 32px));
		padding: 0;
		border: none;
		border-radius: var(--r-lg);
		background: var(--surface);
		color: var(--ink);
		box-shadow: var(--shadow-overlay);
	}
	dialog[open] {
		animation: pop 180ms var(--ease);
	}
	dialog::backdrop {
		background: rgb(20 20 22 / 0.45);
	}
	.panel {
		padding: var(--sp-6);
	}
	header {
		display: flex;
		align-items: center;
		justify-content: space-between;
		margin-bottom: var(--sp-5);
	}
	h2 {
		font-size: var(--text-xl);
	}
	.close {
		display: grid;
		place-items: center;
		width: 36px;
		height: 36px;
		border: none;
		border-radius: 50%;
		background: var(--surface-sunk);
		cursor: pointer;
	}
	.close:hover {
		background: var(--line);
	}

	@keyframes pop {
		from {
			opacity: 0;
			transform: translateY(8px) scale(0.98);
		}
	}

	@media (max-width: 640px) {
		dialog {
			width: 100vw;
			max-width: 100vw;
			margin: auto 0 0;
			border-radius: var(--r-lg) var(--r-lg) 0 0;
		}
	}
</style>
