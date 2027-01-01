import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { List } from './list';
import { Lists } from './lists.svelte.ts';

const fetchMock = vi.fn<typeof fetch>();
const groceries: List = { id: '1', name: 'Groceries', role: 'owner', open_count: 3 };
const exams: List = { id: '2', name: 'Exams', role: 'owner', open_count: 0 };
let lists: Lists;

beforeEach(() => {
	vi.stubGlobal('fetch', fetchMock);
	lists = new Lists();
	lists.all = [groceries, exams];
});

afterEach(() => {
	fetchMock.mockReset();
	vi.unstubAllGlobals();
});

function respond(status: number, body?: unknown) {
	fetchMock.mockResolvedValueOnce(
		new Response(body === undefined ? null : JSON.stringify(body), { status })
	);
}

describe('load', () => {
	it('keeps the order of the server', async () => {
		respond(200, [exams, groceries]);
		await lists.load();
		expect(lists.status).toBe('ready');
		expect(lists.all).toEqual([exams, groceries]);
	});

	it('tells a lost connection from a server error', async () => {
		fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'));
		await lists.load();
		expect([lists.status, lists.unreachable]).toEqual(['failed', true]);

		respond(500, { detail: 'Traceback' });
		await lists.load();
		expect([lists.status, lists.unreachable]).toEqual(['failed', false]);
	});
});

describe('changes', () => {
	it('adds the list the server returns', async () => {
		const added = { ...groceries, id: '3', name: 'New', open_count: 0 };
		respond(201, added);
		await expect(lists.create('New')).resolves.toEqual(added);
		expect(lists.all.map(({ name }) => name)).toEqual(['Groceries', 'Exams', 'New']);
	});

	it('renames in place', async () => {
		respond(200, { ...groceries, name: 'Food' });
		await lists.rename(groceries, 'Food');
		expect(lists.all.map(({ name }) => name)).toEqual(['Food', 'Exams']);
	});

	it('deletes', async () => {
		respond(204);
		await lists.remove(groceries);
		expect(lists.all).toEqual([exams]);
		expect(lists.missing).toBe('');
	});

	it('changes nothing when the server refuses', async () => {
		respond(500, { detail: 'Down' });
		await expect(lists.rename(groceries, 'Food')).rejects.toThrow('Down');
		respond(500, { detail: 'Down' });
		await expect(lists.remove(groceries)).rejects.toThrow('Down');
		expect(lists.all).toEqual([groceries, exams]);
	});

	it('takes a list away when it is gone, until the next change', async () => {
		respond(404, { detail: 'Not found' });
		await lists.rename(groceries, 'Food');
		expect(lists.all).toEqual([exams]);
		expect(lists.missing).toBe('Groceries');

		respond(204);
		await lists.remove(exams);
		expect(lists.missing).toBe('');
	});
});
