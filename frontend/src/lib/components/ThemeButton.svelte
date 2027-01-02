<script lang="ts">
	import { theme } from '#lib/theme.svelte.ts';
	import Icon from './Icon.svelte';

	interface Props {
		/** `bar` and `sidebar` go beside Log out. `corner` is for pages without either. */
		place: 'bar' | 'sidebar' | 'corner';
	}

	let { place }: Props = $props();
</script>

<button
	class={place}
	type="button"
	aria-label={theme.pick('Use dark theme', 'Use light theme')}
	onclick={() => theme.toggle()}
>
	<Icon name={theme.pick('moon', 'sun')} size={18} />
</button>

<style>
	button {
		display: grid;
		width: 44px;
		height: 44px;
		flex: none;
		padding: 0;
		border: 0;
		border-radius: var(--radius-control);
		background: none;
		color: var(--color-text-muted);
		cursor: pointer;
		place-items: center;
	}

	button:hover {
		background: var(--color-hover);
	}

	/* Keeps the button next to Log out, at the end of the bar. */
	.bar {
		margin: 0 -8px 0 auto;
	}

	.sidebar {
		width: 36px;
		height: 36px;
	}

	.corner {
		position: absolute;
		z-index: 1;
		top: 16px;
		right: 16px;
		border: 1px solid var(--color-line);
		background: var(--color-surface);
		box-shadow: var(--shadow-soft);
	}

	.corner:hover {
		background: var(--color-sidebar);
	}

	@media (pointer: coarse) {
		.sidebar {
			width: 44px;
			height: 44px;
		}
	}
</style>
