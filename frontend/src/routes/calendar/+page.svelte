<!--
  calendar/+page.svelte
  Description: Calendar page. Placeholder until it's built in a later phase.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { CalendarDays } from '@lucide/svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
</script>

<h1 class="page-title">Calendar</h1>
<EmptyState icon={CalendarDays} title="No house events yet" text="Guests, parties and quiet hours go here. Coming in phase 4." />
