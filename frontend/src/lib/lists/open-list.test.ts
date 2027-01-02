import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { Item, List } from './list';
import { Lists } from './lists.svelte.ts';
import type { OpenList } from './open-list.svelte.ts';

const groceries: List = { id: 'g', name: 'Groceries', role: 'owner', open_count: 2 };
const exams: List = { id: 'e', name: 'Exams', role: 'owner', open_count: 1 };

function item(id: string, text: string, is_done = false): Item {
	return { id, list_id: 'g', text, is_done, due_date: null, position: 0 };
}
const [rice, milk, eggs] = [item('1', 'Rice'), item('2', 'Milk'), item('3', 'Eggs', true)];

/** A request waiting for the test to answer it. */
interface Call {
	request: string;
	body: unknown;
	answer: (status: number, body?: unknown) => Promise<void>;
	disconnect: () => Promise<void>;
}
let calls: Call[];
let lists: Lists;
let list: OpenList;

const settle = () => new Promise<void>((resolve) => setTimeout(resolve));

beforeEach(async () => {
	calls = [];
	vi.stubGlobal('fetch', (url: string, init: RequestInit) => {
		return new Promise<Response>((resolve, reject) => {
			calls.push({
				request: `${init.method} ${url.replace('/api', '')}`,
				body: init.body ? JSON.parse(init.body as string) : undefined,
				answer: (status, body) => {
					resolve(new Response(body === undefined ? null : JSON.stringify(body), { status }));
					return settle();
				},
				disconnect: () => {
					reject(new TypeError('Failed to fetch'));
					return settle();
				}
			});
		});
	});

	lists = new Lists();
	lists.all = [groceries, exams];
	list = lists.open('g');
	void list.load();
	await settle();
	await next().answer(200, { ...groceries, items: [rice, milk, eggs] });
});

afterEach(() => vi.unstubAllGlobals());

/** The oldest request without an answer. */
function next(): Call {
	const call = calls.shift();
	if (!call) throw new Error('No request was sent');
	return call;
}

const texts = (items: Item[]) => items.map(({ text }) => text);
const openCount = (id = 'g') => lists.all.find((other) => other.id === id)?.open_count;

/** What the screen shows: the open items, the completed ones, and the count in the sidebar. */
const shown = () => [texts(list.groups.todo), texts(list.groups.completed), openCount()];
const atFirst = [['Rice', 'Milk'], ['Eggs'], 2];

describe('loading', () => {
	it('shows the items in the order of the server', () => {
		expect(list.status).toBe('ready');
		expect(shown()).toEqual(atFirst);
	});

	it('knows the name before the items arrive', () => {
		const other = lists.open('e');
		void other.load();
		expect([other.status, other.name]).toEqual(['loading', 'Exams']);
	});

	it('tells a lost connection, a server error and a missing list apart', async () => {
		void list.load();
		await settle();
		await next().disconnect();
		expect([list.status, list.unreachable]).toEqual(['failed', true]);

		void list.load();
		await settle();
		await next().answer(500, { detail: 'Traceback' });
		expect([list.status, list.unreachable]).toEqual(['failed', false]);

		void list.load();
		await settle();
		await next().answer(404, { detail: 'Not found' });
		expect(list.status).toBe('missing');
		expect(lists.all).toEqual([exams]);
	});

	it('ignores a late answer for the list that was open before', async () => {
		void list.load();
		const other = lists.open('e');
		void other.load();
		await settle();
		const [late, current] = [next(), next()];
		await current.answer(200, { ...exams, items: [item('9', 'Physics')] });
		await late.answer(404, { detail: 'Not found' });
		expect(lists.current).toBe(other);
		expect([other.status, texts(other.items)]).toEqual(['ready', ['Physics']]);
	});

	it('ignores an older answer for the same list', async () => {
		void list.load();
		void list.load();
		await settle();
		const [older, newer] = [next(), next()];
		await newer.answer(200, { ...groceries, items: [rice] });
		await older.answer(500);
		expect([list.status, texts(list.items)]).toEqual(['ready', ['Rice']]);
	});

	it('waits for changes that are still being saved', async () => {
		void list.setDone(rice, true);
		await settle();
		void list.load();
		await settle();
		expect(calls.map(({ request }) => request)).toEqual(['PATCH /items/1']);
		await next().answer(200, { ...rice, is_done: true });
		expect(next().request).toBe('GET /lists/g');
	});

	it('keeps newer counts when the shared lists arrive late', async () => {
		void lists.load();
		void list.setDone(rice, true);
		await next().answer(200, [groceries, exams]);
		expect(openCount()).toBe(1);
	});
});

describe('adding and editing', () => {
	it('adds to the end of "To do"', async () => {
		const adding = list.add('Oil');
		await settle();
		expect(calls[0]).toMatchObject({ request: 'POST /lists/g/items', body: { text: 'Oil' } });
		await next().answer(201, item('4', 'Oil'));
		await adding;
		expect(shown()).toEqual([['Rice', 'Milk', 'Oil'], ['Eggs'], 3]);
	});

	it('leaves the message to the form when it fails', async () => {
		const adding = expect(list.add('Oil')).rejects.toThrow('Down');
		await settle();
		await next().answer(500, { detail: 'Down' });
		await adding;
		const editing = expect(list.setText(milk, 'Oat milk')).rejects.toThrow('Down');
		await settle();
		await next().answer(500, { detail: 'Down' });
		await editing;
		expect(list.notice).toBe('');
		expect(shown()).toEqual(atFirst);
	});

	it('sends only the new text', async () => {
		void list.setText(milk, 'Oat milk');
		await settle();
		expect(calls[0]).toMatchObject({ request: 'PATCH /items/2', body: { text: 'Oat milk' } });
		await next().answer(200, { ...milk, text: 'Oat milk' });
		expect(texts(list.groups.todo)).toEqual(['Rice', 'Oat milk']);
	});

	it('says so when the whole list is gone', async () => {
		void list.add('Oil');
		await settle();
		await next().answer(404, { detail: 'Not found' });
		expect(list.status).toBe('missing');
		expect(lists.all).toEqual([exams]);
	});
});

describe('ticking and deleting', () => {
	it('shows at once, before the server answers', async () => {
		void list.setDone(rice, true);
		expect(shown()).toEqual([['Milk'], ['Rice', 'Eggs'], 1]);
		void list.remove(milk);
		expect(shown()).toEqual([[], ['Rice', 'Eggs'], 0]);
		await settle();
		expect(calls.map(({ request, body }) => [request, body])).toEqual([
			['PATCH /items/1', { is_done: true }],
			['DELETE /items/2', undefined]
		]);
	});

	it('undoes only the change that failed', async () => {
		void list.setDone(rice, true);
		void list.setDone(milk, true);
		await settle();
		const [first, second] = [next(), next()];
		await second.disconnect();
		await first.answer(200, { ...rice, is_done: true });
		expect(shown()).toEqual([['Milk'], ['Rice', 'Eggs'], 1]);
		expect(list.notice).toBe(
			'“Milk” was not changed. Could not reach the server. Check your connection and try again.'
		);
	});

	it('puts an item back in its place when deleting fails', async () => {
		void list.remove(rice);
		void list.setDone(eggs, false);
		await settle();
		await next().answer(500, { detail: 'Down' });
		await next().answer(200, { ...eggs, is_done: false });
		expect(shown()).toEqual([['Rice', 'Milk', 'Eggs'], [], 3]);
		expect(list.notice).toBe('“Rice” was not changed. Down');
	});

	it('counts the items when several fail', async () => {
		void list.setDone(rice, true);
		void list.remove(milk);
		await settle();
		await next().answer(500, { detail: 'Down' });
		await next().answer(500, { detail: 'Down' });
		expect(list.notice).toBe('2 items were not changed. Down');
		expect(shown()).toEqual(atFirst);
	});

	it('sends quick taps one after the other, ending with the last', async () => {
		void list.setDone(rice, true);
		await settle();
		void list.setDone(rice, false);
		await settle();
		expect(calls).toHaveLength(1);
		await next().answer(200, { ...rice, is_done: true });
		expect(calls[0]).toMatchObject({ request: 'PATCH /items/1', body: { is_done: false } });
		await next().answer(200, rice);
		expect(shown()).toEqual(atFirst);
		expect(calls).toHaveLength(0);
	});

	it('has nothing to undo when a second tap already went back', async () => {
		void list.setDone(rice, true);
		await settle();
		void list.setDone(rice, false);
		await next().disconnect();
		expect(shown()).toEqual(atFirst);
		expect([list.notice, calls.length]).toEqual(['', 0]);
	});

	it('takes an item away when it is gone, until the next change', async () => {
		void list.setDone(milk, true);
		await settle();
		await next().answer(404, { detail: 'Not found' });
		expect(shown()).toEqual([['Rice'], ['Eggs'], 1]);
		expect(list.notice).toBe('“Milk” no longer exists.');
		void list.setDone(rice, true);
		expect(list.notice).toBe('');
	});

	it('still corrects the count after leaving the page', async () => {
		void list.setDone(rice, true);
		await settle();
		lists.open('e');
		expect(openCount()).toBe(1);
		await next().disconnect();
		expect(openCount()).toBe(2);
	});

	it('shortens a long item in the message', async () => {
		const long = item('5', 'a'.repeat(500));
		void list.add(long.text);
		await settle();
		await next().answer(201, long);
		void list.remove(long);
		await settle();
		await next().answer(500, { detail: 'Down' });
		expect(list.notice).toBe(`“${'a'.repeat(60)}…” was not changed. Down`);
	});
});
