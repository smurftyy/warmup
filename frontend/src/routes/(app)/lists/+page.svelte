<script lang="ts">
	import { onDestroy, tick, type Snippet } from 'svelte';
	import { pageTitle } from '#lib/brand.ts';
	import Icon from '#lib/components/Icon.svelte';
	// Inlined, so that they also show without a connection.
	import checkbox from '#lib/assets/checkbox-character.webp?inline';
	import pencil from '#lib/assets/pencil-character.webp?inline';
	import DeleteListDialog from '#lib/lists/DeleteListDialog.svelte';
	import { groupLists, summary, type List } from '#lib/lists/list.ts';
	import ListRow from '#lib/lists/ListRow.svelte';
	import { getLists } from '#lib/lists/lists.svelte.ts';
	import NameForm from '#lib/lists/NameForm.svelte';

	const lists = getLists();

	let adding = $state(false);
	let deleting = $state<List>();

	let heading: HTMLElement;
	let newButton = $state<HTMLElement>();
	let notice = $state<HTMLElement>();

	onDestroy(() => (lists.missing = ''));

	async function add(name: string) {
		const list = await lists.create(name);
		adding = false;
		await tick();
		document.getElementById(`list-${list.id}`)?.focus();
	}

	async function cancelAdding() {
		adding = false;
		await tick();
		newButton?.focus();
	}

	async function rename(list: List, name: string) {
		await lists.rename(list, name);
		if (lists.missing) await focusAfterRemoval();
	}

	async function remove(list: List) {
		await lists.remove(list);
		deleting = undefined;
		await focusAfterRemoval();
	}

	/** The button that had the focus is gone together with its row. */
	async function focusAfterRemoval() {
		await tick();
		(notice ?? heading).focus();
	}

	function retry() {
		heading.focus();
		void lists.load();
	}
</script>

<svelte:head>
	<title>{pageTitle('Your lists')}</title>
</svelte:head>

{#snippet newListButton()}
	<button class="button" type="button" bind:this={newButton} onclick={() => (adding = true)}>
		<Icon name="plus" />
		New list
	</button>
{/snippet}

{#snippet message(image: string, title: string, text: string, action: Snippet)}
	<div class="card message">
		<img src={image} alt="" />
		<h2>{title}</h2>
		<p>{text}</p>
		{@render action()}
	</div>
{/snippet}

<div class="page">
	<div class="heading">
		<div>
			<h1 tabindex="-1" bind:this={heading}>Your lists</h1>
			{#if lists.status === 'loading'}
				<span class="placeholder" style:width="120px" style:height="12px" style:margin-top="8px"
				></span>
				<span class="visually-hidden" role="status">Loading your lists</span>
			{:else if lists.status === 'ready'}
				<p class="summary">{summary(lists.all)}</p>
			{/if}
		</div>
		{#if lists.status === 'ready' && lists.all.length > 0 && !adding}
			{@render newListButton()}
		{/if}
	</div>

	{#if lists.missing}
		<p class="notice" role="alert" tabindex="-1" bind:this={notice}>
			“{lists.missing}” no longer exists.
		</p>
	{/if}

	{#if lists.status === 'loading'}
		<section>
			<span class="placeholder" style:width="64px" style:height="16px" style:margin="4px 0 16px"
			></span>
			<div class="card">
				{#each [110, 140, 96] as width (width)}
					<div class="loading-row">
						<span class="placeholder tile"></span>
						<div>
							<span
								class="placeholder"
								style:width="{width}px"
								style:height="14px"
								style:margin-bottom="8px"
							></span>
							<span class="placeholder" style:width="72px" style:height="11px"></span>
						</div>
					</div>
				{/each}
			</div>
		</section>
	{:else if lists.status === 'failed'}
		{#snippet tryAgain()}
			<button class="button" type="button" onclick={retry}>Try again</button>
		{/snippet}
		{@render message(
			pencil,
			'We can’t load your lists',
			lists.unreachable
				? 'Check your connection, then try again.'
				: 'The problem is on our side. Try again in a moment.',
			tryAgain
		)}
	{:else}
		{#if adding}
			<div class="card new">
				<NameForm
					label="List name"
					placeholder="For example, Groceries"
					submitLabel="Add list"
					onsave={add}
					oncancel={cancelAdding}
				/>
			</div>
		{:else if lists.all.length === 0}
			{@render message(
				checkbox,
				'No lists yet',
				'Start one and add your first few things.',
				newListButton
			)}
		{/if}

		{#each groupLists(lists.all) as group (group.title)}
			<section>
				<h2>{group.title} <span class="badge">{group.lists.length}</span></h2>
				<ul class="card">
					{#each group.lists as list (list.id)}
						<ListRow
							{list}
							onrename={(name: string) => rename(list, name)}
							ondelete={() => (deleting = list)}
						/>
					{/each}
				</ul>
			</section>
		{/each}
	{/if}
</div>

{#if deleting}
	<DeleteListDialog list={deleting} ondelete={remove} onclose={() => (deleting = undefined)} />
{/if}

<style>
	.page {
		display: grid;
		gap: 28px;
		grid-template-columns: minmax(0, 1fr);
	}

	.heading {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 16px;
	}

	h1 {
		margin-bottom: 2px;
	}

	/* Focused only so that screen readers and the Tab key carry on from here. */
	h1:focus,
	.notice:focus {
		outline: none;
	}

	.summary {
		margin: 0;
		color: var(--color-text-muted);
		font-size: 0.875rem;
		line-height: 20px;
	}

	h2 {
		display: flex;
		align-items: center;
		gap: 8px;
		margin: 0 0 12px;
		font-size: 1rem;
		font-weight: 600;
		line-height: 24px;
	}

	.badge {
		display: inline-grid;
		min-width: 20px;
		height: 20px;
		padding: 0 5px;
		border: 1px solid var(--color-line);
		border-radius: 10px;
		background: var(--color-sidebar);
		color: var(--color-text-muted);
		font-size: 0.75rem;
		font-weight: 500;
		line-height: 1;
		place-items: center;
	}

	.card {
		margin: 0;
		padding: 0;
		border: 1px solid var(--color-line);
		border-radius: var(--radius-card);
		background: var(--color-surface);
		box-shadow: var(--shadow-card);
		list-style: none;
	}

	.new {
		padding: 16px;
	}

	.message {
		display: grid;
		padding: 56px 20px;
		justify-items: center;
		text-align: center;
	}

	.message img {
		height: 170px;
		margin-bottom: 22px;
	}

	.message h2 {
		display: block;
		margin-bottom: 6px;
		font-size: 1.5rem;
		font-weight: 700;
		line-height: 32px;
		letter-spacing: -0.3px;
	}

	.message p {
		max-width: 340px;
		margin-bottom: 22px;
		color: var(--color-text-muted);
		font-size: 0.9375rem;
		line-height: 22px;
	}

	.loading-row {
		display: flex;
		min-height: 67px;
		align-items: center;
		gap: 14px;
		padding: 12px 16px;
	}

	.loading-row + .loading-row {
		border-top: 1px solid var(--color-line);
	}

	.tile {
		width: 40px;
		height: 40px;
		border-radius: var(--radius-tile);
	}
</style>
