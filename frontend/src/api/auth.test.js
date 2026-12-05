import { afterEach, describe, expect, it, vi } from 'vitest';
import { authApi } from './auth.js';

describe('auth refresh concurrency', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('shares one refresh request for concurrent calls in the same auth scope', async () => {
    const calls = [];
    vi.stubGlobal('fetch', vi.fn(async (url) => {
      calls.push(String(url));
      await new Promise((resolve) => setTimeout(resolve, 5));
      if (String(url).endsWith('/auth/csrf')) {
        return { status: 200, ok: true, json: async () => ({ token: 'csrf-test-token' }) };
      }
      return { status: 200, ok: true, json: async () => ({ accessToken: 'access-test-token', expiresIn: 900, user: { role: 'USER' } }) };
    }));

    const [first, second] = await Promise.all([authApi.refresh('USER'), authApi.refresh('USER')]);

    expect(first).toEqual(second);
    expect(calls.filter((url) => url.endsWith('/auth/refresh'))).toHaveLength(1);
  });
});
