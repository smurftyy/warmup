import { createContext } from 'svelte';
import { ApiError, request } from '#lib/api/client.ts';
import type { List } from './list.ts';
import { OpenList } from './open-list.svelte.ts';

/** The signed-in user's lists, shared by the sidebar and the pages. */
export class Lists {
	status = $state<'loading' | 'ready' | 'failed'>('loading');
	all = $state<List[]>([]);
	/** Whether the last load failed because the server gave no answer. */
	unreachable = $state(false);
	/** Name of a list that turned out to be gone during the last change. */
	missing = $state('');
	/** The list whose page was opened last. */
	current = $state.raw<OpenList>();

	/** Every list opened so far, because changes to one can still be saving after leaving its page. */
	// eslint-disable-next-line svelte/prefer-svelte-reactivity -- nothing on the screen reads this
	readonly #opened = new Map<string, OpenList>();

	async load(): Promise<void> {
		this.status = 'loading';
		try {
			const all = await request<List[]>('GET', '/lists');
			// This answer can be older than the changes on an open list.
			this.all = all.map((list) => ({
				...list,
				open_count: this.#opened.get(list.id)?.openCount ?? list.open_count
			}));
			this.status = 'ready';
		} catch (error) {
			if (!(error instanceof ApiError)) throw error;
			this.unreachable = error.status === 0;
			this.status = 'failed';
		}
	}

	async create(name: string): Promise<List> {
		this.missing = '';
		const list = await request<List>('POST', '/lists', { name });
		this.all.push(list);
		return list;
	}

	async rename(list: List, name: string): Promise<void> {
		await this.#change(list, async () => {
			const saved = await request<List>('PATCH', `/lists/${list.id}`, { name });
			this.update(list.id, { name: saved.name });
		});
	}

	async remove(list: List): Promise<void> {
		await this.#change(list, async () => {
			await request('DELETE', `/lists/${list.id}`);
			this.drop(list.id);
		});
	}

	/** Runs a change. A 404 takes the list away and sets `missing` instead of throwing. */
	async #change(list: List, run: () => Promise<void>): Promise<void> {
		this.missing = '';
		try {
			await run();
		} catch (error) {
			if (!(error instanceof ApiError && error.status === 404)) throw error;
			this.drop(list.id);
			this.missing = list.name;
		}
	}

	/** Makes a list the current one and returns it. Its items still have to be loaded. */
	open(id: string): OpenList {
		let list = this.#opened.get(id);
		if (!list) {
			list = new OpenList(id, this);
			this.#opened.set(id, list);
		}
		this.current = list;
		return list;
	}

	/** Changes what the app knows about a list, without asking the server. */
	update(id: string, changes: Partial<List>): void {
		this.all = this.all.map((list) => (list.id === id ? { ...list, ...changes } : list));
	}

	/** Takes away a list that no longer exists. */
	drop(id: string): void {
		this.all = this.all.filter((list) => list.id !== id);
	}
}

/** Set by the signed-in layout, so the lists are forgotten when the user logs out. */
export const [getLists, setLists] = createContext<Lists>();
