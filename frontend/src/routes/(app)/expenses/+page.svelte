<!--
  expenses/+page.svelte
  Description: Money page. Placeholder until it's built in a later phase.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { Wallet } from '@lucide/svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
</script>

<h1 class="page-title">Money</h1>
<EmptyState icon={Wallet} title="Expenses land here soon" text="Add, split and settle shared costs. Coming in phase 3." />
