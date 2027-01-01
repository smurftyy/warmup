import { describe, expect, it } from 'vitest';
import { ApiError } from '#lib/api/client.ts';
import { pickErrorPage } from './error-page';

const list = '/(app)/lists/[id]';
const unknown = (error: unknown) => ({ kind: 'unknown', error }) as const;

describe('pickErrorPage', () => {
	it('shows "page not found" for an address that matches no route', () => {
		const caught = { kind: 'framework', error: { status: 404, message: 'Not Found' } } as const;
		expect(pickErrorPage(caught, null, true)).toBe('page-not-found');
	});

	it('shows "something went wrong" for any other framework error', () => {
		const caught = { kind: 'framework', error: { status: 500, message: 'Loop' } } as const;
		expect(pickErrorPage(caught, null, true)).toBe('unexpected');
	});

	it('shows "can\'t reach the server" when a request got no answer', () => {
		const caught = unknown(new ApiError(0, 'Could not reach the server.'));
		expect(pickErrorPage(caught, list, true)).toBe('unreachable');
	});

	it('shows "can\'t reach the server" when page code cannot load offline', () => {
		const caught = unknown(new TypeError('Failed to fetch dynamically imported module'));
		expect(pickErrorPage(caught, list, false)).toBe('unreachable');
	});

	it('shows "list not found" for an API 404 on the list page only', () => {
		const caught = unknown(new ApiError(404, 'Not found'));
		expect(pickErrorPage(caught, list, true)).toBe('list-not-found');
		expect(pickErrorPage(caught, '/(app)/lists', true)).toBe('unexpected');
	});

	it.each([new ApiError(500, 'Traceback'), new Error('bug'), 'thrown text', undefined])(
		'shows "something went wrong" for %s',
		(error) => {
			expect(pickErrorPage(unknown(error), list, true)).toBe('unexpected');
		}
	);
});
