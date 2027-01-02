import { runInThisContext } from 'node:vm';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import appHtml from '../app.html?raw';
import errorHtml from '../error.html?raw';

let saved: string | null;
let storageBlocked: boolean;
let deviceIsDark: boolean;
let deviceChanged: () => void;
let root: { theme?: string };
let bars: { content: string; dataset: Record<string, string> };

beforeEach(() => {
	saved = null;
	storageBlocked = false;
	deviceIsDark = false;
	root = {};
	bars = { content: 'light bars', dataset: { light: 'light bars', dark: 'dark bars' } };

	const refuse = () => {
		if (storageBlocked) throw new Error('Storage is blocked');
	};
	vi.stubGlobal('localStorage', {
		getItem: () => {
			refuse();
			return saved;
		},
		setItem: (key: string, value: string) => {
			refuse();
			saved = value;
		}
	});
	vi.stubGlobal('matchMedia', () => ({
		get matches() {
			return deviceIsDark;
		},
		addEventListener: (type: string, listener: () => void) => (deviceChanged = listener)
	}));
	vi.stubGlobal('document', { documentElement: { dataset: root }, querySelector: () => bars });
});

afterEach(() => vi.unstubAllGlobals());

/** A fresh copy each time, as after a page refresh. */
async function start() {
	vi.resetModules();
	return (await import('./theme.svelte')).theme;
}

function setDevice(dark: boolean) {
	deviceIsDark = dark;
	deviceChanged();
}

describe('theme', () => {
	it.each([
		[false, 'light'],
		[true, 'dark']
	])('follows the device on a first visit (dark: %s)', async (dark, expected) => {
		deviceIsDark = dark;
		const theme = await start();
		expect(theme.current).toBe(expected);
		expect(root.theme).toBe(expected);
		expect(bars.content).toBe(`${expected} bars`);
		expect(saved).toBeNull();
	});

	it('follows the device when it changes', async () => {
		const theme = await start();
		setDevice(true);
		expect(theme.current).toBe('dark');
		setDevice(false);
		expect(theme.current).toBe('light');
	});

	it('keeps the choice after a refresh, whatever the device does', async () => {
		(await start()).toggle();
		expect(root.theme).toBe('dark');
		expect(bars.content).toBe('dark bars');

		const theme = await start();
		expect(theme.current).toBe('dark');
		setDevice(true);
		setDevice(false);
		expect(theme.current).toBe('dark');
	});

	it('switches back and forth', async () => {
		const theme = await start();
		theme.toggle();
		theme.toggle();
		expect(theme.current).toBe('light');
		expect(saved).toBe('light');
	});

	it('still switches when storage is blocked', async () => {
		storageBlocked = true;
		const theme = await start();
		theme.toggle();
		expect(theme.current).toBe('dark');
		setDevice(false);
		expect(theme.current).toBe('dark');
	});

	it('ignores a saved value it does not know', async () => {
		saved = 'blue';
		deviceIsDark = true;
		expect((await start()).current).toBe('dark');
	});

	it('picks the version for the current theme', async () => {
		const theme = await start();
		expect(theme.pick('sun', 'moon')).toBe('sun');
		theme.toggle();
		expect(theme.pick('sun', 'moon')).toBe('moon');
	});
});

/** Runs the script inside an HTML file. */
function runScript(html: string) {
	const script = /<script>([^]*?)<\/script>/.exec(html);
	if (!script) throw new Error('No script');
	runInThisContext(script[1]);
}

describe('the script in app.html', () => {
	it.each([
		[null, false, 'light'],
		[null, true, 'dark'],
		['light', true, 'light'],
		['dark', false, 'dark'],
		['blue', true, 'dark']
	])('agrees with the app (saved: %s, dark device: %s)', async (choice, dark, expected) => {
		saved = choice;
		deviceIsDark = dark;
		runScript(appHtml);
		expect(root.theme).toBe(expected);
		expect(bars.content).toBe(`${expected} bars`);
		expect((await start()).current).toBe(expected);
	});

	it('follows the device when storage is blocked', () => {
		storageBlocked = true;
		deviceIsDark = true;
		runScript(appHtml);
		expect(root.theme).toBe('dark');
	});
});

describe('the script in error.html', () => {
	it('uses the saved choice, and otherwise leaves it to the device', () => {
		runScript(errorHtml);
		expect(root.theme).toBeUndefined();
		saved = 'dark';
		runScript(errorHtml);
		expect(root.theme).toBe('dark');
	});

	it('works when storage is blocked', () => {
		storageBlocked = true;
		runScript(errorHtml);
		expect(root.theme).toBeUndefined();
	});
});
