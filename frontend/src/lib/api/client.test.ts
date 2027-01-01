import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { ApiError, onSessionExpired, request } from './client';

const fetchMock = vi.fn<typeof fetch>();

beforeEach(() => {
	vi.stubGlobal('fetch', fetchMock);
	vi.stubEnv('VITE_API_BASE_URL', '');
});

afterEach(() => {
	fetchMock.mockReset();
	vi.unstubAllGlobals();
	vi.unstubAllEnvs();
});

function respond(status: number, body?: unknown) {
	fetchMock.mockResolvedValue(
		new Response(body === undefined ? null : JSON.stringify(body), { status })
	);
}

async function failure(): Promise<ApiError> {
	const error: unknown = await request('POST', '/auth/login', {}).catch((e: unknown) => e);
	expect(error).toBeInstanceOf(ApiError);
	return error as ApiError;
}

describe('request', () => {
	it('sends the cookie and a JSON body, and returns the parsed response', async () => {
		const user = { id: '1', email: 'ada@example.com' };
		respond(200, user);

		await expect(request('POST', '/auth/login', { email: user.email })).resolves.toEqual(user);
		expect(fetchMock).toHaveBeenCalledWith('/api/auth/login', {
			method: 'POST',
			credentials: 'include',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ email: user.email })
		});
	});

	it('sends no body or content type when there is nothing to send', async () => {
		respond(200, []);
		await request('GET', '/lists');
		expect(fetchMock).toHaveBeenCalledWith('/api/lists', { method: 'GET', credentials: 'include' });
	});

	it('returns undefined for a 204', async () => {
		respond(204);
		await expect(request('POST', '/auth/logout')).resolves.toBeUndefined();
	});

	it('uses the configured base URL and ignores a trailing slash', async () => {
		vi.stubEnv('VITE_API_BASE_URL', 'https://api.example.com/api/');
		respond(200, []);
		await request('GET', '/lists');
		expect(fetchMock.mock.calls[0][0]).toBe('https://api.example.com/api/lists');
	});
});

describe('errors', () => {
	it('reads detail as text', async () => {
		respond(401, { detail: 'Wrong email or password' });
		expect(await failure()).toMatchObject({
			status: 401,
			message: 'Wrong email or password',
			fields: {}
		});
	});

	it('reads detail as a list, keeping the first message for each field', async () => {
		respond(422, {
			detail: [
				{ loc: ['body', 'email'], msg: 'Email is required', type: 'missing' },
				{ loc: ['body', 'email'], msg: 'Email is invalid', type: 'value_error' },
				{ loc: ['body', 'password'], msg: 'Password is required', type: 'missing' }
			]
		});
		expect(await failure()).toMatchObject({
			status: 422,
			message: 'Email is required',
			fields: { email: 'Email is required', password: 'Password is required' }
		});
	});

	it('falls back to a general message when the body is not JSON', async () => {
		fetchMock.mockResolvedValue(new Response('<h1>Bad gateway</h1>', { status: 502 }));
		expect(await failure()).toMatchObject({
			status: 502,
			message: 'Something went wrong. Please try again.'
		});
	});

	it('reports an unreachable server as status 0', async () => {
		fetchMock.mockRejectedValue(new TypeError('Failed to fetch'));
		expect((await failure()).status).toBe(0);
	});

	it('reports a successful response that is not JSON', async () => {
		fetchMock.mockResolvedValue(new Response('<!doctype html>', { status: 200 }));
		expect((await failure()).message).toBe('The server sent a response the app could not read.');
	});
});

describe('onSessionExpired', () => {
	const expired = vi.fn(() => Promise.resolve());

	beforeEach(() => {
		expired.mockClear();
		onSessionExpired(expired);
	});

	it('runs before a 401 from any other request is thrown', async () => {
		respond(401, { detail: 'Not logged in' });
		await expect(request('GET', '/lists')).rejects.toMatchObject({ status: 401 });
		expect(expired).toHaveBeenCalledOnce();
	});

	it.each(['/auth/login', '/auth/me'])('ignores a 401 from %s', async (path) => {
		respond(401, { detail: 'No' });
		await expect(request('POST', path)).rejects.toMatchObject({ status: 401 });
		expect(expired).not.toHaveBeenCalled();
	});

	it('ignores other errors', async () => {
		respond(404, { detail: 'Not found' });
		await expect(request('GET', '/lists/1')).rejects.toMatchObject({ status: 404 });
		expect(expired).not.toHaveBeenCalled();
	});
});
