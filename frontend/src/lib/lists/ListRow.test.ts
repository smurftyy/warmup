import { render } from 'svelte/server';
import { expect, it } from 'vitest';
import type { List } from './list';
import ListRow from './ListRow.svelte';

function row(role: List['role']): string {
	const list = { id: '1', name: 'Groceries', role, open_count: 4 };
	const props = { list, onrename: () => Promise.resolve(), ondelete: () => {} };
	return render(ListRow, { props }).body;
}

it('gives the owner a menu to rename and delete', () => {
	const html = row('owner');
	expect(html).toContain('More for Groceries');
	expect(html).toContain('Rename');
	expect(html).toContain('Delete list');
	expect(html).not.toContain('shared with you');
});

it('tells a collaborator that the list is shared, without a menu', () => {
	const html = row('collaborator');
	expect(html).toContain('4 items left, shared with you');
	expect(html).not.toMatch(/More for|Rename|Delete/);
});
