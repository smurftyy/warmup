import { ApiError, request } from '#lib/api/client.ts';
import { setCurrentUser, type User } from './session.ts';

export type AuthMode = 'login' | 'signup';
export type AuthField = 'email' | 'password';

export interface Credentials {
	email: string;
	password: string;
}

export interface AuthErrors {
	/** Shown above the fields. */
	form?: string;
	email?: string;
	password?: string;
	/** The email belongs to an existing account, so the form offers a link to log in. */
	emailTaken?: boolean;
}

/** Logs in or signs up. Returns the messages to show, or null once the user is logged in. */
export async function authenticate(
	mode: AuthMode,
	{ email, password }: Credentials
): Promise<AuthErrors | null> {
	const trimmedEmail = email.trim();
	const errors: AuthErrors = {};
	if (!trimmedEmail) errors.email = 'Enter your email.';
	if (!password) {
		errors.password = mode === 'login' ? 'Enter your password.' : 'Enter a password.';
	}
	if (errors.email || errors.password) return errors;

	try {
		setCurrentUser(
			await request<User>('POST', `/auth/${mode}`, { email: trimmedEmail, password })
		);
		return null;
	} catch (error) {
		if (error instanceof ApiError) return toAuthErrors(mode, error);
		throw error;
	}
}

export async function logOut(): Promise<void> {
	await request('POST', '/auth/logout');
	setCurrentUser(null);
}

function toAuthErrors(mode: AuthMode, error: ApiError): AuthErrors {
	// One message for every 401, so it never reveals whether the account exists.
	if (error.status === 401 && mode === 'login') return { form: 'Wrong email or password.' };

	if (error.status === 409 && mode === 'signup') {
		return { email: 'This email already has an account.', emailTaken: true };
	}

	if (error.status === 429) return { form: 'Too many attempts. Wait a little, then try again.' };

	if (error.status === 422) {
		const { email, password } = error.fields;
		if (email || password) return { email, password };
	}

	return { form: error.message };
}
