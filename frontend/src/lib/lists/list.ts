import type { IconName } from '#lib/components/Icon.svelte';

export interface List {
	id: string;
	name: string;
	role: 'owner' | 'collaborator';
	/** How many items are not done. */
	open_count: number;
}

/** One thing to do in a list. */
export interface Item {
	id: string;
	list_id: string;
	text: string;
	is_done: boolean;
	due_date: string | null;
	position: number;
}

/** The message to show for a list name, or undefined when the name is fine. */
export function nameError(name: string): string | undefined {
	return textError(name, 100, 'Enter a name for the list.');
}

/** The message to show for an item's text, or undefined when the text is fine. */
export function itemError(text: string): string | undefined {
	return textError(text, 500, 'Enter something to do.');
}

function textError(text: string, max: number, whenEmpty: string): string | undefined {
	const trimmed = text.trim();
	if (!trimmed) return whenEmpty;
	// Counts an emoji as one character, like the database does.
	if ([...trimmed].length > max) return `Use ${max} characters or fewer.`;
}

export function itemsLeft(count: number): string {
	if (count === 0) return 'Nothing left to do';
	return count === 1 ? '1 item left' : `${count} items left`;
}

export function totalOpen(lists: List[]): number {
	return lists.reduce((total, list) => total + list.open_count, 0);
}

export function summary(lists: List[]): string {
	if (lists.length === 0) return 'Nothing to do yet';
	const total = totalOpen(lists);
	return total === 0 ? itemsLeft(0) : `${itemsLeft(total)} to do`;
}

/** The groups on the lists screen, without empty ones. Keeps the order of the lists. */
export function groupLists(lists: List[]): { title: string; lists: List[] }[] {
	return [
		{ title: 'To do', lists: lists.filter((list) => list.open_count > 0) },
		{ title: 'All clear', lists: lists.filter((list) => list.open_count === 0) }
	].filter((group) => group.lists.length > 0);
}

/** Splits items into the two groups on the list page. Keeps their order. */
export function groupItems(items: Item[]): { todo: Item[]; completed: Item[] } {
	return {
		todo: items.filter((item) => !item.is_done),
		completed: items.filter((item) => item.is_done)
	};
}

export type TileColour = 'teal' | 'lavender' | 'amber' | 'rose';

const TILES: { words: string[]; icon: IconName; colour: TileColour }[] = [
	{ words: ['grocer', 'shop', 'food'], icon: 'bag', colour: 'teal' },
	{
		words: ['exam', 'study', 'revision', 'class', 'read', 'book'],
		icon: 'book',
		colour: 'lavender'
	},
	{ words: ['hack', 'work', 'project'], icon: 'bolt', colour: 'amber' },
	{ words: ['home', 'house', 'chore', 'clean'], icon: 'house', colour: 'rose' }
];

/** Picks an icon and colour from the list's name. The first matching row wins. */
export function listTile(name: string): { icon: IconName; colour: TileColour } {
	const lower = name.toLowerCase();
	const match = TILES.find(({ words }) => words.some((word) => lower.includes(word)));
	return match ?? { icon: 'lists', colour: 'teal' };
}
