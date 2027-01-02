import { ApiError, request } from '#lib/api/client.ts';
import { groupItems, type Item, type List } from './list.ts';
import type { Lists } from './lists.svelte.ts';

interface Entry {
	/** What the screen shows. */
	item: Item;
	/** The done state the server has. It differs from the item's while a change is being saved. */
	savedDone: boolean;
	/** Deleted on the screen, but the server has not confirmed it yet. */
	removed: boolean;
}

/** One list with its items. Every change also updates the counts in the shared lists. */
export class OpenList {
	readonly id: string;
	status = $state<'loading' | 'ready' | 'failed' | 'missing'>('loading');
	/** Whether the last load failed because the server gave no answer. */
	unreachable = $state(false);
	#details = $state.raw<List>();
	/** What went wrong with the last changes to existing items. */
	notice = $state('');

	#entries = $state.raw<Entry[]>([]);

	readonly #lists: Lists;
	/** The last request for each item, so that requests for one item never overtake each other. */
	// eslint-disable-next-line svelte/prefer-svelte-reactivity -- nothing on the screen reads this
	readonly #saving = new Map<string, Promise<void>>();
	/** Items named in the notice. */
	// eslint-disable-next-line svelte/prefer-svelte-reactivity -- nothing on the screen reads this
	readonly #unsaved = new Set<string>();
	#latestLoad = 0;
	#loadedOnce = false;

	constructor(id: string, lists: Lists) {
		this.id = id;
		this.#lists = lists;
	}

	// Not $derived: that stops updating when the page that opened the list closes, and a change
	// can still be saving then.
	get items(): Item[] {
		return this.#entries.filter((entry) => !entry.removed).map((entry) => entry.item);
	}

	get groups(): { todo: Item[]; completed: Item[] } {
		return groupItems(this.items);
	}

	/** The name, as soon as the shared lists or this list's own answer has it. */
	get name(): string {
		return this.#known?.name ?? '';
	}

	get shared(): boolean {
		return this.#known?.role === 'collaborator';
	}

	/** How many items are not done, as far as the app knows when the items did not load. */
	get knownCount(): number | undefined {
		return this.openCount ?? this.#known?.open_count;
	}

	get #known(): List | undefined {
		return this.#lists.all.find((list) => list.id === this.id) ?? this.#details;
	}

	/** How many items are not done, or undefined before the items have loaded. */
	get openCount(): number | undefined {
		return this.#loadedOnce ? this.groups.todo.length : undefined;
	}

	async load(): Promise<void> {
		const load = ++this.#latestLoad;
		this.status = 'loading';
		this.#clearNotice();
		// Otherwise the answer could miss a change that is still on its way.
		await Promise.all(this.#saving.values());

		try {
			const { items, ...details } = await request<List & { items: Item[] }>(
				'GET',
				`/lists/${this.id}`
			);
			if (load !== this.#latestLoad) return;
			this.#entries = items.map(toEntry);
			this.#loadedOnce = true;
			this.#details = details;
			this.status = 'ready';
			this.#lists.update(this.id, details);
		} catch (error) {
			if (!(error instanceof ApiError)) throw error;
			if (load !== this.#latestLoad) return;
			if (error.status === 404) {
				this.#setMissing();
			} else {
				this.unreachable = error.status === 0;
				this.status = 'failed';
			}
		}
	}

	async add(text: string): Promise<void> {
		this.#clearNotice();
		await this.#queue('new', async () => {
			try {
				const item = await request<Item>('POST', `/lists/${this.id}/items`, { text });
				this.#setEntries([...this.#entries, toEntry(item)]);
			} catch (error) {
				if (!(error instanceof ApiError && error.status === 404)) throw error;
				this.#setMissing();
			}
		});
	}

	async setText(item: Item, text: string): Promise<void> {
		this.#clearNotice();
		await this.#queue(item.id, async () => {
			try {
				const saved = await request<Item>('PATCH', `/items/${item.id}`, { text });
				this.#change(item.id, ({ item }) => ({ item: { ...item, text: saved.text } }));
			} catch (error) {
				if (!(error instanceof ApiError && error.status === 404)) throw error;
				this.#setGone(item);
			}
		});
	}

	/** Shows at once. Quick changes to one item are sent in turn, ending with the last one. */
	async setDone(item: Item, done: boolean): Promise<void> {
		this.#clearNotice();
		this.#change(item.id, ({ item }) => ({ item: { ...item, is_done: done } }));

		await this.#queue(item.id, async () => {
			const entry = this.#find(item.id);
			if (!entry || entry.item.is_done === entry.savedDone) return;
			const { is_done } = entry.item;
			try {
				await request('PATCH', `/items/${item.id}`, { is_done });
				this.#change(item.id, () => ({ savedDone: is_done }));
			} catch (error) {
				this.#undo(item, error, ({ item, savedDone }) => ({
					item: { ...item, is_done: savedDone }
				}));
			}
		});
	}

	/** Shows at once. */
	async remove(item: Item): Promise<void> {
		this.#clearNotice();
		this.#change(item.id, () => ({ removed: true }));

		await this.#queue(item.id, async () => {
			if (!this.#find(item.id)) return;
			try {
				await request('DELETE', `/items/${item.id}`);
				this.#setEntries(this.#entries.filter((entry) => entry.item.id !== item.id));
			} catch (error) {
				this.#undo(item, error, () => ({ removed: false }));
			}
		});
	}

	/** Resolves when nothing is being saved for this item. */
	async settled(item: Item): Promise<void> {
		await this.#saving.get(item.id);
	}

	#queue(key: string, send: () => Promise<void>): Promise<void> {
		const result = (this.#saving.get(key) ?? Promise.resolve()).then(send);
		const settled = result
			.catch(() => {})
			.then(() => {
				if (this.#saving.get(key) === settled) this.#saving.delete(key);
			});
		this.#saving.set(key, settled);
		return result;
	}

	/** Takes back one item's change and says so. A 404 takes the item away instead. */
	#undo(item: Item, error: unknown, change: (entry: Entry) => Partial<Entry>): void {
		if (error instanceof ApiError && error.status === 404) {
			this.#setGone(item);
			return;
		}

		const before = this.#find(item.id);
		this.#change(item.id, change);
		if (!(error instanceof ApiError)) throw error;

		// Nothing to report if the item already went back, or was deleted in the meantime.
		const after = this.#find(item.id);
		if (!before || !after || after.removed) return;
		if (before.removed === after.removed && before.item.is_done === after.item.is_done) return;

		this.#unsaved.add(item.id);
		const count = this.#unsaved.size;
		const what = count === 1 ? `${quote(after.item)} was` : `${count} items were`;
		this.notice = `${what} not changed. ${error.message}`;
	}

	#setGone(item: Item): void {
		this.#setEntries(this.#entries.filter((entry) => entry.item.id !== item.id));
		this.#unsaved.clear();
		this.notice = `${quote(item)} no longer exists.`;
	}

	#setMissing(): void {
		this.status = 'missing';
		this.#lists.drop(this.id);
	}

	#clearNotice(): void {
		this.#unsaved.clear();
		this.notice = '';
	}

	#find(id: string): Entry | undefined {
		return this.#entries.find((entry) => entry.item.id === id);
	}

	#change(id: string, change: (entry: Entry) => Partial<Entry>): void {
		this.#setEntries(
			this.#entries.map((entry) =>
				entry.item.id === id ? { ...entry, ...change(entry) } : entry
			)
		);
	}

	#setEntries(entries: Entry[]): void {
		this.#entries = entries;
		if (this.openCount !== undefined) {
			this.#lists.update(this.id, { open_count: this.openCount });
		}
	}
}

function toEntry(item: Item): Entry {
	return { item, savedDone: item.is_done, removed: false };
}

/** The item's text in quotes, shortened because it can be 500 characters long. */
function quote({ text }: Item): string {
	const characters = [...text];
	return `“${characters.length > 60 ? `${characters.slice(0, 60).join('').trimEnd()}…` : text}”`;
}
