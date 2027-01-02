<script lang="ts">
	import { tick } from 'svelte';
	import Icon from '#lib/components/Icon.svelte';
	import { itemError, type Item } from './list.ts';
	import NameForm from './NameForm.svelte';
	import type { OpenList } from './open-list.svelte.ts';

	interface Props {
		list: OpenList;
		item: Item;
	}

	let { list, item }: Props = $props();

	let editing = $state(false);
	let editButton = $state<HTMLElement>();

	async function edit() {
		// A change that fails moves the row to its old group, and the form would be lost.
		await list.settled(item);
		editing = true;
	}

	async function save(text: string) {
		if (text !== item.text) await list.setText(item, text);
		await stopEditing();
	}

	async function stopEditing() {
		editing = false;
		await tick();
		editButton?.focus();
	}
</script>

<li class={{ editing, done: item.is_done }}>
	<label>
		<span class="hit">
			<input
				id="item-{item.id}"
				type="checkbox"
				checked={item.is_done}
				disabled={editing}
				aria-label={editing ? item.text : undefined}
				onchange={(event) => list.setDone(item, event.currentTarget.checked)}
			/>
			<span class="tick"><Icon name="check" size={14} /></span>
		</span>
		{#if !editing}<span class="text">{item.text}</span>{/if}
	</label>
	{#if editing}
		<NameForm
			label="New text for {item.text}"
			hideLabel
			initial={item.text}
			submitLabel="Save"
			field="text"
			check={itemError}
			onsave={save}
			oncancel={stopEditing}
		/>
	{:else}
		<div class="actions">
			<button
				class="button secondary small edit"
				type="button"
				aria-label="Edit {item.text}"
				bind:this={editButton}
				onclick={edit}
			>
				<span class="word">Edit</span>
				<span class="pencil"><Icon name="pencil" size={18} /></span>
			</button>
			<button
				class="delete"
				type="button"
				aria-label="Delete {item.text}"
				onclick={() => list.remove(item)}
			>
				<Icon name="trash" size={18} />
			</button>
		</div>
	{/if}
</li>

<style>
	li {
		display: flex;
		min-height: 57px;
		align-items: flex-start;
		gap: 8px;
		padding: 6px 16px 6px 4px;
	}

	li + :global(li) {
		border-top: 1px solid var(--color-line);
	}

	.editing {
		padding-block: 12px;
	}

	label {
		display: flex;
		min-width: 0;
		flex: 1;
		align-items: flex-start;
		cursor: pointer;
	}

	.editing label {
		flex: none;
		cursor: auto;
	}

	.hit {
		display: grid;
		width: 44px;
		height: 44px;
		flex: none;
		place-items: center;
	}

	.hit > * {
		grid-area: 1 / 1;
	}

	input {
		width: 20px;
		height: 20px;
		margin: 0;
		border: 1.5px solid var(--color-checkbox-line);
		border-radius: var(--radius-small);
		appearance: none;
		background: var(--color-surface);
		cursor: inherit;
	}

	input:checked {
		border-color: var(--color-accent);
		background: linear-gradient(180deg, var(--color-accent-top), var(--color-accent));
	}

	.tick {
		color: #fff;
		pointer-events: none;
	}

	input:not(:checked) + .tick {
		display: none;
	}

	.text {
		min-width: 0;
		padding: 11px 0;
		font-size: 0.9375rem;
		line-height: 22px;
	}

	.done .text {
		color: var(--color-text-muted);
		text-decoration: line-through;
	}

	.actions {
		display: flex;
		min-height: 44px;
		flex: none;
		align-items: center;
		gap: 8px;
	}

	.pencil {
		display: none;
	}

	.delete {
		display: grid;
		width: 36px;
		height: 36px;
		flex: none;
		padding: 0;
		border: 0;
		border-radius: var(--radius-control);
		background: none;
		color: var(--color-text-muted);
		cursor: pointer;
		place-items: center;
	}

	.delete:hover {
		background: var(--color-sidebar);
		color: var(--color-text);
	}

	@media (max-width: 899px), (pointer: coarse) {
		.edit {
			min-height: 44px;
		}

		.delete {
			width: 44px;
			height: 44px;
		}
	}

	@media (max-width: 599px) {
		li {
			padding-right: 8px;
		}

		.editing {
			padding: 12px;
		}

		.editing label,
		.word {
			display: none;
		}

		.actions {
			gap: 0;
		}

		.edit {
			width: 44px;
			padding: 0;
			border: 0;
			background: none;
			box-shadow: none;
			color: var(--color-text-muted);
		}

		.pencil {
			display: block;
		}
	}
</style>
