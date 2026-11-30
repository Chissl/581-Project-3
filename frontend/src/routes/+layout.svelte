<!--
  +layout.svelte
  Description: Root layout. Loads fonts and global styles, wraps every page in the app shell.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import '@fontsource/bricolage-grotesque/500.css';
	import '@fontsource/bricolage-grotesque/600.css';
	import '@fontsource/bricolage-grotesque/700.css';
	import '@fontsource-variable/inter';
	import '#lib/styles/tokens.css';
	import '#lib/styles/global.css';
	import favicon from '#lib/assets/favicon.svg';
	import AppShell from '#lib/components/AppShell.svelte';
	import { household, roommates } from '#lib/mock.js';

	let { children } = $props();
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
	<title>Roommate Manager</title>
</svelte:head>

<AppShell {household} {roommates}>
	{@render children()}
</AppShell>
