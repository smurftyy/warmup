<script lang="ts">
	import Icon from '#lib/components/Icon.svelte';
	import { listTile } from './list.ts';

	interface Props {
		/** The list's name. It decides the icon and the colour. */
		name: string;
		small?: boolean;
	}

	let { name, small = false }: Props = $props();

	const tile = $derived(listTile(name));
</script>

<span class={[tile.colour, { small }]}><Icon name={tile.icon} size={small ? 14 : 20} /></span>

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
