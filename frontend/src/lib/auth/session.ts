import { ApiError, request } from '#lib/api/client.ts';

export interface User {
	id: string;
	email: string;
}

let current: Promise<User | null> | undefined;

/** The signed-in user, or null. Asks the server once, then remembers the answer. */
export function currentUser(): Promise<User | null> {
	return (current ??= fetchUser());
}

/** Records a login (the user) or the end of a session (null). */
export function setCurrentUser(user: User | null): void {
	current = Promise.resolve(user);
}

async function fetchUser(): Promise<User | null> {
	try {
		return await request<User>('GET', '/auth/me');
	} catch (error) {
		if (error instanceof ApiError && error.status === 401) return null;
		// No answer does not mean signed out, so the next call asks again.
		current = undefined;
		throw error;
	}
}
