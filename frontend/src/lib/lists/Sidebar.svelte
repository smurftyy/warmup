<script lang="ts">
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { APP_NAME } from '#lib/brand.ts';
	import LogOutButton from '#lib/auth/LogOutButton.svelte';
	import type { User } from '#lib/auth/session.ts';
	import Icon from '#lib/components/Icon.svelte';
	import Logo from '#lib/components/Logo.svelte';
	import ThemeButton from '#lib/components/ThemeButton.svelte';
	import { totalOpen } from './list.ts';
	import { getLists } from './lists.svelte.ts';
	import ListTile from './ListTile.svelte';

	interface Props {
		user: User;
	}

	let { user }: Props = $props();

	const lists = getLists();
	const withOpenItems = $derived(lists.all.filter((list) => list.open_count > 0).length);
	// Only when the open list has items. Otherwise the card adds up all the lists.
	const progress = $derived.by(() => {
		const list = lists.current;
		if (list?.id !== page.params.id) return undefined;
		if (list?.status !== 'ready' || list.items.length === 0) return undefined;
		const done = list.groups.completed.length;
		return { name: list.name, done, total: list.items.length };
	});
	const isCurrent = (href: string) => (page.url.pathname === href ? 'page' : undefined);
</script>

<aside>
	<a class="brand" href={resolve('/(app)/lists')}><Logo />{APP_NAME}</a>

	<nav aria-label="Lists">
		<a
			class="item all"
			href={resolve('/(app)/lists')}
			aria-current={isCurrent(resolve('/(app)/lists'))}
		>
			<Icon name="lists" />
			<span class="name">All lists</span>
			{#if lists.status === 'ready'}<span class="count">{lists.all.length}</span>{/if}
		</a>

		{#if lists.status !== 'failed'}<p class="title">Your lists</p>{/if}
		<div class="scroll">
			{#if lists.status === 'loading'}
				{#each [96, 120, 84] as width (width)}
					<div class="item">
						<span class="placeholder" style:width="24px" style:height="24px"></span>
						<span class="placeholder" style:width="{width}px" style:height="12px"></span>
					</div>
				{/each}
			{:else if lists.status === 'ready'}
				{#each lists.all as list (list.id)}
					{const href = $derived(resolve('/(app)/lists/[id]', { id: list.id }))}
					<a class="item" {href} aria-current={isCurrent(href)}>
						<ListTile name={list.name} size="small" />
						<span class="name">{list.name}</span>
						{#if list.open_count > 0}
							<span class="count">{list.open_count}<span class="visually-hidden"> left</span></span>
						{/if}
					</a>
				{:else}
					<p class="empty">Nothing here yet</p>
				{/each}
			{/if}
		</div>
	</nav>

	{#if progress}
		<div class="left">
			<p>
				<span class="name">{progress.name}</span>
				<b class="done">{progress.done} of {progress.total} done</b>
			</p>
			<div class="bar">
				<div style:width="{(progress.done / progress.total) * 100}%"></div>
			</div>
		</div>
	{:else if lists.status === 'ready' && lists.all.length > 0}
		<div class="left">
			<p>Left to do <b>{totalOpen(lists.all)}</b></p>
			<p>
				{#if withOpenItems === 0}
					All clear
				{:else}
					Across {withOpenItems}
					{withOpenItems === 1 ? 'list' : 'lists'}
				{/if}
			</p>
		</div>
	{/if}

	<div class="account">
		<span class="avatar" aria-hidden="true">{user.email.charAt(0).toUpperCase()}</span>
		<span class="email" title={user.email}>{user.email}</span>
		<ThemeButton place="sidebar" />
		<LogOutButton iconOnly />
	</div>
</aside>

<style>
	aside {
		display: none;
	}

	@media (min-width: 900px) {
		aside {
			position: sticky;
			top: 0;
			display: flex;
			width: 250px;
			height: 100dvh;
			flex: none;
			flex-direction: column;
			padding: 16px;
			border-right: 1px solid var(--color-line);
			background: var(--color-sidebar);
		}
	}

	.brand {
		display: flex;
		min-height: 44px;
		flex: none;
		align-items: center;
		gap: 10px;
		margin: -4px 0 12px;
		padding: 0 8px;
		color: var(--color-text);
		font-weight: 600;
		line-height: 22px;
		letter-spacing: -0.1px;
		text-decoration: none;
	}

	nav {
		display: flex;
		min-height: 0;
		flex: 1;
		flex-direction: column;
	}

	.item {
		display: flex;
		min-height: 40px;
		flex: none;
		align-items: center;
		gap: 10px;
		padding: 0 10px;
		border: 1px solid transparent;
		border-radius: var(--radius-control);
		color: var(--color-text);
		font-size: 0.875rem;
		text-decoration: none;
	}

	a.item:hover {
		background: var(--color-hover);
	}

	/* Inside the item, because the scrolling part would cut off a ring around it. */
	a.item:focus-visible {
		outline-offset: -3px;
	}

	a.item[aria-current] {
		border-color: var(--color-line);
		background: var(--color-surface);
		box-shadow: var(--shadow-card);
		font-weight: 600;
	}

	.all {
		font-size: 0.9375rem;
		font-weight: 600;
	}

	.all :global(svg) {
		color: var(--color-accent);
	}

	.name,
	.email {
		min-width: 0;
		flex: 1;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}

	.count {
		color: var(--color-text-muted);
		font-size: 0.8125rem;
		font-weight: 500;
		font-variant-numeric: tabular-nums;
	}

	.title {
		margin: 16px 0 6px;
		padding: 0 8px;
		color: var(--color-text-muted);
		font-size: 0.8125rem;
		font-weight: 500;
	}

	.scroll {
		position: relative;
		display: flex;
		min-height: 0;
		flex: 1;
		flex-direction: column;
		gap: 4px;
		overflow-y: auto;
	}

	.empty {
		margin: 0;
		padding: 4px 8px;
		color: var(--color-text-muted);
		font-size: 0.875rem;
		line-height: 20px;
	}

	.left {
		margin: 16px 0;
		padding: 12px 14px;
		border: 1px solid var(--color-line);
		border-radius: var(--radius-card);
		background: var(--color-surface);
		box-shadow: var(--shadow-card);
		color: var(--color-text-muted);
		font-size: 0.8125rem;
	}

	.left p {
		display: flex;
		align-items: baseline;
		gap: 0.3em;
		margin: 0;
	}

	.left b {
		margin-left: auto;
		color: var(--color-text);
		font-size: 0.9375rem;
		font-weight: 600;
	}

	.left .done {
		flex: none;
		font-size: inherit;
	}

	.bar {
		height: 6px;
		margin-top: 10px;
		overflow: hidden;
		border-radius: 3px;
		background: var(--color-accent-tint);
	}

	.bar div {
		height: 100%;
		border-radius: 3px;
		background: var(--color-accent);
	}

	.account {
		position: relative;
		display: flex;
		align-items: center;
		gap: 10px;
		padding-top: 10px;
		border-top: 1px solid var(--color-line);
		font-size: 0.8125rem;
		font-weight: 500;
	}

	.avatar {
		display: grid;
		width: 32px;
		height: 32px;
		flex: none;
		border-radius: 50%;
		background: var(--color-accent-tint);
		color: var(--color-accent);
		font-size: 0.9375rem;
		font-weight: 600;
		place-items: center;
	}
</style>
