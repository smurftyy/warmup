<script lang="ts">
	import { tick } from 'svelte';
	import { resolve } from '$app/paths';
	import Icon from '#lib/components/Icon.svelte';
	import { itemsLeft, nameError, type List } from './list.ts';
	import ListTile from './ListTile.svelte';
	import NameForm from './NameForm.svelte';

	interface Props {
		list: List;
		onrename: (name: string) => Promise<void>;
		ondelete: () => void;
	}

	let { list, onrename, ondelete }: Props = $props();

	const menuId = $props.id();
	let renaming = $state(false);
	let menu = $state<HTMLElement>();
	let menuButton = $state<HTMLElement>();

	const isOwner = $derived(list.role === 'owner');
	const href = $derived(resolve('/(app)/lists/[id]', { id: list.id }));

	async function save(name: string) {
		if (name !== list.name) await onrename(name);
		await stopRenaming();
	}

	async function stopRenaming() {
		renaming = false;
		await tick();
		menuButton?.focus();
	}

	function askToDelete() {
		menu?.hidePopover();
		// Closing the dialog gives the focus back to this button.
		menuButton?.focus();
		ondelete();
	}
</script>

<li class={{ renaming }}>
	<div class="tile"><ListTile name={list.name} /></div>
	{#if renaming}
		<NameForm
			label="New name for {list.name}"
			hideLabel
			initial={list.name}
			submitLabel="Save"
			field="name"
			check={nameError}
			onsave={save}
			oncancel={stopRenaming}
		/>
	{:else}
		<div class="text">
			<a class="name" id="list-{list.id}" {href}><span>{list.name}</span></a>
			<p class="muted">{itemsLeft(list.open_count)}{isOwner ? '' : ', shared with you'}</p>
		</div>
		<a class="button secondary small open" {href} aria-label="Open {list.name}">Open</a>
		{#if isOwner}
			<button
				class="more"
				type="button"
				aria-label="More for {list.name}"
				popovertarget={menuId}
				bind:this={menuButton}
			>
				<Icon name="more" />
			</button>
			<!-- A popover sits above everything, and closes on Escape or a click outside. -->
			<div class="menu" id={menuId} popover="auto" bind:this={menu}>
				<button type="button" onclick={() => (renaming = true)}>
					<Icon name="pencil" />
					Rename
				</button>
				<button class="delete" type="button" onclick={askToDelete}>
					<Icon name="trash" />
					Delete list
				</button>
			</div>
		{:else}
			<span class="no-menu"></span>
		{/if}
	{/if}
</li>

<style>
	li {
		position: relative;
		display: flex;
		align-items: center;
		gap: 8px;
		min-height: 67px;
		padding: 12px 16px;
	}

	li + :global(li) {
		border-top: 1px solid var(--color-line);
	}

	.tile {
		margin-right: 6px;
	}

	.text {
		flex: 1;
		min-width: 0;
	}

	.name {
		color: var(--color-text);
		font-size: 0.9375rem;
		font-weight: 600;
		line-height: 20px;
		text-decoration: none;
	}

	.name:hover {
		text-decoration: underline;
	}

	.name span {
		display: -webkit-box;
		overflow: hidden;
		-webkit-box-orient: vertical;
		-webkit-line-clamp: 2;
		line-clamp: 2;
	}

	.more,
	.no-menu {
		flex: none;
		width: 36px;
		height: 36px;
	}

	.more {
		display: grid;
		padding: 0;
		border: 0;
		border-radius: var(--radius-control);
		background: none;
		color: var(--color-text-muted);
		cursor: pointer;
		place-items: center;
	}

	.more:hover,
	.more:has(+ :popover-open) {
		background: var(--color-sidebar);
		color: var(--color-text);
	}

	.menu {
		width: 176px;
		padding: 6px;
		border: 1px solid var(--color-line);
		border-radius: var(--radius-card);
		background: var(--color-surface);
		box-shadow: var(--shadow-dialog);
	}

	/* Without support for this, the menu opens in the middle of the screen. */
	@supports (position-area: bottom) {
		.menu {
			margin: 3px 0;
			inset: auto;
			position-area: bottom span-left;
			position-try-fallbacks: flip-block;
		}
	}

	.menu button {
		display: flex;
		width: 100%;
		min-height: 40px;
		align-items: center;
		gap: 10px;
		padding: 0 10px;
		border: 0;
		border-radius: 8px;
		background: none;
		color: var(--color-text);
		font-size: 0.9375rem;
		font-weight: 500;
		cursor: pointer;
	}

	.menu button:hover {
		background: var(--color-sidebar);
	}

	.menu button :global(svg) {
		color: var(--color-text-muted);
	}

	.menu .delete,
	.menu .delete :global(svg) {
		color: var(--color-danger);
	}

	@media (max-width: 899px), (pointer: coarse) {
		li {
			padding-right: 12px;
		}

		.more,
		.no-menu {
			width: 44px;
			height: 44px;
			margin-right: -8px;
		}

		.menu button,
		.open {
			min-height: 44px;
		}

		/* The whole row opens the list, apart from the buttons on top. */
		.name::after {
			position: absolute;
			inset: 0;
			border-radius: var(--radius-card);
			content: '';
		}

		.more,
		.open {
			position: relative;
		}

		@supports (position-area: bottom) {
			.menu {
				margin-right: 8px;
			}
		}
	}

	@media (max-width: 599px) {
		.open,
		.no-menu,
		.renaming .tile {
			display: none;
		}

		.name:hover {
			text-decoration: none;
		}
	}
</style>
