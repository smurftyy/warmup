/** Placeholder name. Change it here and the logo in components/Logo.svelte. */
export const APP_NAME = 'App name';

export function pageTitle(page: string): string {
	return `${page} | ${APP_NAME}`;
}
