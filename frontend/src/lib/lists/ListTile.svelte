<script lang="ts">
	import Icon from '#lib/components/Icon.svelte';
	import { listTile } from './list.ts';

	interface Props {
		/** The list's name. It decides the icon and the colour. */
		name: string;
		size?: 'small' | 'medium' | 'large';
	}

	let { name, size = 'medium' }: Props = $props();

	const ICON_SIZES = { small: 14, medium: 20, large: 24 };

	const tile = $derived(listTile(name));
</script>

<span class={[tile.colour, size]}><Icon name={tile.icon} size={ICON_SIZES[size]} /></span>

<style>
	span {
		display: grid;
		flex: none;
		width: 40px;
		height: 40px;
		border: 1px solid;
		border-radius: var(--radius-tile);
		place-items: center;
	}

	.small {
		width: 24px;
		height: 24px;
		border-radius: var(--radius-small);
	}

	.large {
		width: 48px;
		height: 48px;
		border-radius: 12px;
	}

	.teal {
		border-color: var(--color-accent-line);
		background: var(--color-accent-tint);
		color: var(--color-accent);
	}

	.amber {
		border-color: var(--amber-line);
		background: var(--amber-tint);
		color: var(--amber);
	}

	.lavender {
		border-color: var(--lavender-line);
		background: var(--lavender-tint);
		color: var(--lavender);
	}

	.rose {
		border-color: var(--rose-line);
		background: var(--rose-tint);
		color: var(--rose);
	}
</style>
