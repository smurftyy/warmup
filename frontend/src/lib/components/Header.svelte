<script lang="ts">
	import type { Snippet } from 'svelte';
	import { resolve } from '$app/paths';
	import { APP_NAME } from '#lib/brand.ts';
	import Logo from './Logo.svelte';

	interface Props {
		/** Shown at the end of the header. */
		actions?: Snippet;
	}

	let { actions }: Props = $props();
</script>

<!-- From 900px wide, the sidebar takes its place. -->
<header>
	<a href={resolve('/(app)/lists')}>
		<Logo />
		{APP_NAME}
	</a>
	{@render actions?.()}
</header>

<style>
	header {
		position: relative;
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: 8px 12px;
		padding: 8px var(--gutter);
		border-bottom: 1px solid var(--color-line);
		background: var(--color-sidebar);
	}

	@media (min-width: 900px) {
		header {
			display: none;
		}
	}

	a {
		display: inline-flex;
		align-items: center;
		gap: 10px;
		min-height: 44px;
		color: var(--color-text);
		font-weight: 600;
		line-height: 22px;
		letter-spacing: -0.1px;
		text-decoration: none;
	}
</style>
