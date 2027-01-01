import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { authenticate, logOut, type AuthMode } from './auth';

const fetchMock = vi.fn<typeof fetch>();
const ada = { email: 'ada@example.com', password: 'correct horse' };
const modes: AuthMode[] = ['login', 'signup'];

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

describe('empty fields', () => {
	it.each([
		['login', { email: 'Enter your email.', password: 'Enter your password.' }],
		['signup', { email: 'Enter your email.', password: 'Enter a password.' }]
	] as const)('%s names each empty field and sends nothing', async (mode, expected) => {
		await expect(authenticate(mode, { email: '  ', password: '' })).resolves.toEqual(expected);
		expect(fetchMock).not.toHaveBeenCalled();
	});

	it('reports only the field that is empty', async () => {
		await expect(authenticate('login', { ...ada, password: '' })).resolves.toEqual({
			password: 'Enter your password.'
		});
	});
});

describe('success', () => {
	it.each(modes)('%s posts to its endpoint and returns no errors', async (mode) => {
		respond(200, { id: '1', email: ada.email });
		await expect(
			authenticate(mode, { email: ` ${ada.email} `, password: ' spaces kept ' })
		).resolves.toBeNull();

		const [url, init] = fetchMock.mock.calls[0];
		expect(url).toBe(`/api/auth/${mode}`);
		expect(init?.method).toBe('POST');
		expect(init?.body).toBe(JSON.stringify({ email: ada.email, password: ' spaces kept ' }));
	});
});

describe('server errors', () => {
	it('shows one fixed message for a 401 at login, whatever the server says', async () => {
		respond(401, { detail: 'No account with that email' });
		await expect(authenticate('login', ada)).resolves.toEqual({ form: 'Wrong email or password.' });
	});

	it('marks the email as taken for a 409 at sign-up', async () => {
		respond(409, { detail: 'Email already registered' });
		await expect(authenticate('signup', ada)).resolves.toEqual({
			email: 'This email already has an account.',
			emailTaken: true
		});
	});

	it.each(modes)('%s puts each 422 message on its field', async (mode) => {
		respond(422, {
			detail: [
				{ loc: ['body', 'email'], msg: 'Email is not valid', type: 'value_error' },
				{ loc: ['body', 'password'], msg: 'Password is too short', type: 'value_error' }
			]
		});
		await expect(authenticate(mode, ada)).resolves.toEqual({
			email: 'Email is not valid',
			password: 'Password is too short'
		});
	});

	it('shows a 422 that names no known field above the form', async () => {
		respond(422, { detail: [{ loc: ['body'], msg: 'Body is not valid', type: 'value_error' }] });
		await expect(authenticate('signup', ada)).resolves.toEqual({ form: 'Body is not valid' });
	});

	it.each(modes)('%s explains a 429', async (mode) => {
		respond(429, { detail: 'Rate limited' });
		await expect(authenticate(mode, ada)).resolves.toEqual({
			form: 'Too many attempts. Wait a little, then try again.'
		});
	});

	it.each(modes)('%s shows the ApiError message for anything else', async (mode) => {
		respond(503, { detail: 'Down for maintenance' });
		await expect(authenticate(mode, ada)).resolves.toEqual({ form: 'Down for maintenance' });
	});

	it('explains when the server cannot be reached', async () => {
		fetchMock.mockRejectedValue(new TypeError('Failed to fetch'));
		await expect(authenticate('login', ada)).resolves.toEqual({
			form: 'Could not reach the server. Check your connection and try again.'
		});
	});
});

it('logs out through the API', async () => {
	respond(204);
	await logOut();
	expect(fetchMock).toHaveBeenCalledWith('/api/auth/logout', {
		method: 'POST',
		credentials: 'include'
	});
});
