<!--
  groceries/+page.svelte
  Description: Groceries page. Placeholder until it's built in a later phase.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { ShoppingBasket } from '@lucide/svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
</script>

<h1 class="page-title">Groceries</h1>
<EmptyState icon={ShoppingBasket} title="The list is empty" text="Add what the house needs and check things off. Coming in phase 4." />
