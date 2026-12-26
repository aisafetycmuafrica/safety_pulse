// Author: Paola Bashige <pbashige@andrew.cmu.edu>
import { describe, expect, it, vi } from "vitest";

import messages from "../../messages/en.json";

// getRequestConfig only registers the loader with Next.js; return the loader itself
// so the test can call it directly.
vi.mock("next-intl/server", () => ({
  getRequestConfig: (loader: unknown) => loader,
}));

describe("i18n request config", () => {
  it("loads the English locale and its messages", async () => {
    const { default: loadConfig, DEFAULT_LOCALE } = await import("./request");
    const load = loadConfig as unknown as () => Promise<{ locale: string; messages: unknown }>;
    const config = await load();
    expect(DEFAULT_LOCALE).toBe("en");
    expect(config.locale).toBe("en");
    expect(config.messages).toEqual(messages);
  });
});
