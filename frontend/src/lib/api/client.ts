const DEFAULT_BASE_URL = '/api';

type Method = 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';

/** A failed API request. `status` is 0 when the server could not be reached. */
export class ApiError extends Error {
	readonly status: number;
	/** Messages for individual inputs, keyed by field name, from a 422 response. */
	readonly fields: Record<string, string>;

	constructor(status: number, message: string, fields: Record<string, string> = {}) {
		super(message);
		this.name = 'ApiError';
		this.status = status;
		this.fields = fields;
	}
}

/** Here a 401 is an answer (wrong password, nobody signed in), not a session that ended. */
const SESSION_CHECKS = ['/auth/login', '/auth/me'];

let sessionExpired: (() => Promise<void>) | undefined;

/** Sets what to do when a request fails because the session has ended. */
export function onSessionExpired(handler: () => Promise<void>): void {
	sessionExpired = handler;
}

/**
 * Sends a request with the session cookie and returns the parsed JSON body, or
 * undefined for a 204. `path` is relative to the API base URL, e.g. `/auth/login`.
 */
export async function request<T = void>(method: Method, path: string, body?: unknown): Promise<T> {
	const init: RequestInit = { method, credentials: 'include' };
	if (body !== undefined) {
		init.headers = { 'Content-Type': 'application/json' };
		init.body = JSON.stringify(body);
	}

	let response: Response;
	try {
		response = await fetch(baseUrl() + path, init);
	} catch {
		throw new ApiError(0, 'Could not reach the server. Check your connection and try again.');
	}

	if (!response.ok) {
		if (response.status === 401 && !SESSION_CHECKS.includes(path)) await sessionExpired?.();
		throw await toApiError(response);
	}
	if (response.status === 204) return undefined as T;

	try {
		return (await response.json()) as T;
	} catch {
		throw new ApiError(response.status, 'The server sent a response the app could not read.');
	}
}

function baseUrl(): string {
	const configured = import.meta.env.VITE_API_BASE_URL as string | undefined;
	return (configured || DEFAULT_BASE_URL).replace(/\/+$/, '');
}

/** FastAPI sends `detail` as text for errors we raise and as a list for a 422. */
async function toApiError(response: Response): Promise<ApiError> {
	const fallback = 'Something went wrong. Please try again.';
	const body: unknown = await response.json().catch(() => null);
	const detail = isRecord(body) ? body.detail : undefined;

	if (typeof detail === 'string' && detail) return new ApiError(response.status, detail);
	if (!Array.isArray(detail)) return new ApiError(response.status, fallback);

	const fields: Record<string, string> = {};
	const messages: string[] = [];
	for (const entry of detail as unknown[]) {
		if (!isRecord(entry) || typeof entry.msg !== 'string') continue;
		messages.push(entry.msg);
		// loc looks like ["body", "email"]; an error about the whole body has no field.
		const field: unknown = Array.isArray(entry.loc) ? entry.loc[1] : undefined;
		if (typeof field === 'string' && !(field in fields)) fields[field] = entry.msg;
	}
	return new ApiError(response.status, messages[0] ?? fallback, fields);
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null;
}
