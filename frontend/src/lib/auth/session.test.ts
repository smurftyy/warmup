import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

const fetchMock = vi.fn<typeof fetch>();
const ada = { id: '1', email: 'ada@example.com' };
let session: typeof import('./session');

beforeEach(async () => {
	vi.stubGlobal('fetch', fetchMock);
	// A fresh copy each time, as after a page refresh.
	vi.resetModules();
	session = await import('./session');
});

afterEach(() => {
	fetchMock.mockReset();
	vi.unstubAllGlobals();
});

const json = (status: number, body: unknown) => new Response(JSON.stringify(body), { status });

describe('currentUser', () => {
	it('asks the server once and remembers the user', async () => {
		fetchMock.mockResolvedValue(json(200, ada));
		await expect(Promise.all([session.currentUser(), session.currentUser()])).resolves.toEqual([
			ada,
			ada
		]);
		await session.currentUser();
		expect(fetchMock).toHaveBeenCalledOnce();
		expect(fetchMock.mock.calls[0][0]).toBe('/api/auth/me');
	});

	it('is null when the server says nobody is signed in', async () => {
		fetchMock.mockResolvedValue(json(401, { detail: 'Not logged in' }));
		await expect(session.currentUser()).resolves.toBeNull();
	});

	it.each([
		['the server cannot be reached', () => fetchMock.mockRejectedValueOnce(new TypeError()), 0],
		['the server fails', () => fetchMock.mockResolvedValueOnce(json(500, {})), 500]
	])('throws instead of signing out when %s, then asks again', async (_, fail, status) => {
		fail();
		await expect(session.currentUser()).rejects.toMatchObject({ status });
		fetchMock.mockResolvedValueOnce(json(200, ada));
		await expect(session.currentUser()).resolves.toEqual(ada);
	});

	it('follows a login and a logout without asking the server', async () => {
		session.setCurrentUser(ada);
		await expect(session.currentUser()).resolves.toEqual(ada);
		session.setCurrentUser(null);
		await expect(session.currentUser()).resolves.toBeNull();
		expect(fetchMock).not.toHaveBeenCalled();
	});
});
