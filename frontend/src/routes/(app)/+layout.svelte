<script lang="ts">
	import { page } from '$app/state';
	import Header from '#lib/components/Header.svelte';
	import LogOutButton from '#lib/auth/LogOutButton.svelte';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	// Every error except a missing list fills the screen, without the header.
	const fullScreen = $derived(page.error && page.error.page !== 'list-not-found');
</script>

{#if !fullScreen}
	<Header>
		{#snippet actions()}
			<LogOutButton />
		{/snippet}
	</Header>
{/if}

<main class={{ content: !fullScreen }}>{@render children()}</main>

<style>
	.content {
		max-width: calc(var(--content-width) + 2 * var(--gutter));
		margin-inline: auto;
		padding: 28px var(--gutter);
	}
</style>
