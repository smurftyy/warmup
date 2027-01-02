<script lang="ts">
	import { tick } from 'svelte';
	import { resolve } from '$app/paths';
	import { pageTitle } from '#lib/brand.ts';
	import Icon from '#lib/components/Icon.svelte';
	import MessageCard from '#lib/components/MessageCard.svelte';
	import checkbox from '#lib/assets/checkbox-pointing.svg';
	import checkboxDark from '#lib/assets/checkbox-pointing-dark.svg';
	// Inlined, so that they also show without a connection.
	import pencil from '#lib/assets/pencil-waiting.svg?inline';
	import pencilDark from '#lib/assets/pencil-waiting-dark.svg?inline';
	import ErrorState from '#lib/errors/ErrorState.svelte';
	import { theme } from '#lib/theme.svelte.ts';
	import ItemRow from './ItemRow.svelte';
	import { itemError, itemsLeft, type Item } from './list.ts';
	import { getLists } from './lists.svelte.ts';
	import ListTile from './ListTile.svelte';
	import NameForm from './NameForm.svelte';

	interface Props {
		id: string;
	}

	let { id }: Props = $props();

	const lists = getLists();
	// The route makes a new component for each list.
	// svelte-ignore state_referenced_locally
	const list = lists.open(id);
	void list.load();

	let showCompleted = $state(true);
	let heading = $state<HTMLElement>();

	const summary = $derived.by(() => {
		const shared = list.shared ? ', shared with you' : '';
		if (list.status === 'ready' && list.items.length === 0) return `Nothing to do yet${shared}`;
		return list.knownCount === undefined ? '' : itemsLeft(list.knownCount) + shared;
	});

	// Ticking, deleting and undoing take a row out of the page, and the focus with it.
	$effect.pre(() => {
		void list.items;
		const focused = document.activeElement;
		const row = focused?.closest('li');
		const box = row?.querySelector<HTMLElement>('[id^="item-"]');
		if (!focused || !row || !box) return;

		const ids = [row, row.nextElementSibling, row.previousElementSibling].map(
			(element) => element?.querySelector('[id^="item-"]')?.id
		);
		// After a tap or click, the page should not jump to where the row went.
		const preventScroll = !focused.matches(':focus-visible');
		void tick().then(() => {
			if (focused.isConnected) return;
			const next = ids.map((id) => id && document.getElementById(id)).find(Boolean);
			(next || heading)?.focus({ preventScroll });
		});
	});

	function retry() {
		heading?.focus();
		void list.load();
		if (lists.status === 'failed') void lists.load();
	}
</script>

<svelte:head>
	{#if list.status !== 'missing'}<title>{pageTitle(list.name || 'List')}</title>{/if}
</svelte:head>

{#snippet rows(items: Item[])}
	<ul class="card">
		{#each items as item (item.id)}
			<ItemRow {list} {item} />
		{/each}
	</ul>
{/snippet}

{#if list.status === 'missing'}
	<ErrorState kind="list-not-found" />
{:else}
	<div class="page">
		<a class="back" href={resolve('/(app)/lists')}><Icon name="back" />All lists</a>

		<div class="heading">
			<div class="tile"><ListTile name={list.name} size="large" /></div>
			<div>
				<h1 tabindex="-1" bind:this={heading}>{list.name || 'List'}</h1>
				{#if list.status === 'loading'}
					<span class="placeholder" style:width="84px" style:height="12px" style:margin-top="8px"
					></span>
					<span class="visually-hidden" role="status">Loading this list</span>
				{:else if summary}
					<p class="muted">{summary}</p>
				{/if}
			</div>
		</div>

		{#if list.status === 'failed'}
			<MessageCard
				image={theme.pick(pencil, pencilDark)}
				title="We can’t load this list"
				text={list.unreachable
					? 'Check your connection, then try again.'
					: 'The problem is on our side. Try again in a moment.'}
			>
				<button class="button" type="button" onclick={retry}>Try again</button>
			</MessageCard>
		{:else}
			<NameForm
				label="New item"
				hideLabel
				placeholder="Add something to do"
				icon="add"
				submitLabel="Add item"
				disabled={list.status === 'loading'}
				field="text"
				check={itemError}
				onsave={(text: string) => list.add(text)}
			/>
		{/if}

		{#if list.notice}<p class="notice" role="alert">{list.notice}</p>{/if}

		{#if list.status === 'loading'}
			<section>
				<span class="placeholder" style:width="64px" style:height="16px" style:margin="4px 0 16px"
				></span>
				<div class="card">
					{#each [110, 170, 90] as width (width)}
						<div class="loading-row">
							<span class="placeholder" style:width="20px" style:height="20px"></span>
							<span class="placeholder" style:width="{width}px" style:height="14px"></span>
						</div>
					{/each}
				</div>
			</section>
		{:else if list.status === 'ready'}
			{#if list.items.length === 0}
				<MessageCard
					image={theme.pick(checkbox, checkboxDark)}
					title="Nothing here yet"
					text="Add the first thing you need to do."
				/>
			{/if}

			{#if list.groups.todo.length > 0}
				<section>
					<h2 class="group-title">
						To do <span class="badge">{list.groups.todo.length}</span>
					</h2>
					{@render rows(list.groups.todo)}
				</section>
			{/if}

			{#if list.groups.completed.length > 0}
				<section>
					<h2 class={['group-title', { closed: !showCompleted }]}>
						<button
							class="fold"
							type="button"
							aria-expanded={showCompleted}
							onclick={() => (showCompleted = !showCompleted)}
						>
							Completed <span class="badge">{list.groups.completed.length}</span>
							<span class="arrow"><Icon name="down" /></span>
						</button>
					</h2>
					{#if showCompleted}{@render rows(list.groups.completed)}{/if}
				</section>
			{/if}
		{/if}
	</div>
{/if}

<style>
	.back {
		display: none;
	}

	.heading {
		display: flex;
		align-items: flex-start;
		gap: 16px;
	}

	.heading > :last-child {
		min-width: 0;
	}

	.tile {
		margin-top: 3px;
	}

	h1 {
		margin-bottom: 2px;
	}

	/* Focused only so that screen readers and the Tab key carry on from here. */
	h1:focus {
		outline: none;
	}

	/* Stays in view while scrolling, because the item can be far down. */
	.notice {
		position: sticky;
		z-index: 1;
		top: 12px;
	}

	.loading-row {
		display: flex;
		min-height: 57px;
		align-items: center;
		gap: 12px;
		padding: 6px 16px;
	}

	.loading-row + .loading-row {
		border-top: 1px solid var(--color-line);
	}

	.closed {
		margin: 0;
	}

	.fold {
		display: inline-flex;
		min-height: 44px;
		align-items: center;
		gap: 8px;
		margin: -10px 0;
		padding: 0;
		border: 0;
		border-radius: var(--radius-small);
		background: none;
		color: inherit;
		font-weight: 600;
		cursor: pointer;
	}

	.arrow {
		color: var(--color-text-muted);
	}

	.closed .arrow {
		transform: rotate(-90deg);
	}

	@media (max-width: 899px) {
		.back {
			display: inline-flex;
			min-height: 44px;
			align-items: center;
			justify-self: start;
			gap: 6px;
			margin: -16px 0 -18px -4px;
			font-size: 0.9375rem;
			font-weight: 500;
			text-decoration: none;
		}
	}
</style>
