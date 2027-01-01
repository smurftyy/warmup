import { describe, expect, it } from 'vitest';
import { groupLists, itemsLeft, listTile, nameError, summary, type List } from './list';

const list = (name: string, open_count: number): List => ({
	id: name,
	name,
	role: 'owner',
	open_count
});

describe('groupLists', () => {
	it('splits by open items and keeps the order', () => {
		const groups = groupLists([list('a', 2), list('b', 0), list('c', 1), list('d', 0)]);
		expect(groups.map(({ title, lists }) => [title, lists.map(({ name }) => name)])).toEqual([
			['To do', ['a', 'c']],
			['All clear', ['b', 'd']]
		]);
	});

	it('leaves out an empty group', () => {
		expect(groupLists([list('a', 0)]).map(({ title }) => title)).toEqual(['All clear']);
		expect(groupLists([list('a', 1)]).map(({ title }) => title)).toEqual(['To do']);
		expect(groupLists([])).toEqual([]);
	});
});

describe('counts', () => {
	it.each([
		[0, 'Nothing left to do'],
		[1, '1 item left'],
		[3, '3 items left']
	])('says %i as "%s"', (count, text) => {
		expect(itemsLeft(count)).toBe(text);
	});

	it.each([
		[[], 'Nothing to do yet'],
		[[list('a', 0)], 'Nothing left to do'],
		[[list('a', 1), list('b', 0)], '1 item left to do'],
		[[list('a', 3), list('b', 7)], '10 items left to do']
	])('sums up all lists', (lists, text) => {
		expect(summary(lists)).toBe(text);
	});
});

describe('nameError', () => {
	it.each(['', '   '])('asks for a name for "%s"', (name) => {
		expect(nameError(name)).toBe('Enter a name for the list.');
	});

	it('allows 1 to 100 characters after trimming', () => {
		expect(nameError('a')).toBeUndefined();
		expect(nameError(`  ${'a'.repeat(100)}  `)).toBeUndefined();
		expect(nameError('🛒'.repeat(100))).toBeUndefined();
		expect(nameError('a'.repeat(101))).toBe('Use 100 characters or fewer.');
	});
});

describe('listTile', () => {
	it.each([
		['Groceries', 'bag', 'teal'],
		['SHOPPING', 'bag', 'teal'],
		['Exam revision', 'book', 'lavender'],
		['Course forms and books', 'book', 'lavender'],
		['Hackathon', 'bolt', 'amber'],
		['Weekend chores', 'house', 'rose'],
		['Birthday ideas', 'lists', 'teal']
	])('gives %s the %s icon in %s', (name, icon, colour) => {
		expect(listTile(name)).toMatchObject({ icon, colour });
	});

	it('uses the first matching row', () => {
		expect(listTile('House project').icon).toBe('bolt');
	});
});
