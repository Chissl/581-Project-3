<!--
  chores/+page.svelte
  Description: Chores page. Placeholder until it's built in a later phase.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { ListChecks } from '@lucide/svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
</script>

<h1 class="page-title">Chores</h1>
<EmptyState icon={ListChecks} title="No chores yet" text="Chores with an assignee and due date show up here. Coming in phase 4." />
