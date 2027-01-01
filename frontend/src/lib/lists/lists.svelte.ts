import { createContext } from 'svelte';
import { ApiError, request } from '#lib/api/client.ts';
import type { List } from './list.ts';

/** The signed-in user's lists, shared by the sidebar and the pages. */
export class Lists {
	status = $state<'loading' | 'ready' | 'failed'>('loading');
	all = $state<List[]>([]);
	/** Whether the last load failed because the server gave no answer. */
	unreachable = $state(false);
	/** Name of a list that turned out to be gone during the last change. */
	missing = $state('');

	async load(): Promise<void> {
		this.status = 'loading';
		try {
			this.all = await request<List[]>('GET', '/lists');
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
			this.all = this.all.map((other) => (other.id === saved.id ? saved : other));
		});
	}

	async remove(list: List): Promise<void> {
		await this.#change(list, async () => {
			await request('DELETE', `/lists/${list.id}`);
			this.#drop(list);
		});
	}

	/** Runs a change. A 404 takes the list away and sets `missing` instead of throwing. */
	async #change(list: List, run: () => Promise<void>): Promise<void> {
		this.missing = '';
		try {
			await run();
		} catch (error) {
			if (!(error instanceof ApiError && error.status === 404)) throw error;
			this.#drop(list);
			this.missing = list.name;
		}
	}

	#drop(list: List): void {
		this.all = this.all.filter((other) => other.id !== list.id);
	}
}

/** Set by the signed-in layout, so the lists are forgotten when the user logs out. */
export const [getLists, setLists] = createContext<Lists>();
