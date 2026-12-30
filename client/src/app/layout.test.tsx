// Author: Paola Bashige <pbashige@andrew.cmu.edu>
import type { ReactNode } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";

import messages from "../../messages/en.json";

// next/font only works inside the Next.js compiler. Use fixed class names instead.
vi.mock("next/font/google", () => ({
  Inter: () => ({ variable: "font-inter" }),
  Geist_Mono: () => ({ variable: "font-geist-mono" }),
}));

// Read metadata from the real English messages, as the server would.
vi.mock("next-intl/server", () => ({
  getTranslations: async (namespace: "Metadata") => (key: "title" | "description") =>
    messages[namespace][key],
}));

// The provider needs the Next.js request context, so pass children straight through.
vi.mock("next-intl", () => ({
  NextIntlClientProvider: ({ children }: { children: ReactNode }) => children,
}));

describe("RootLayout", () => {
  it("sets the page title and description from the English messages", async () => {
    const { generateMetadata } = await import("./layout");
    await expect(generateMetadata()).resolves.toEqual({
      title: messages.Metadata.title,
      description: messages.Metadata.description,
    });
  });

  it("renders an English document with the font classes and the page content", async () => {
    const { default: RootLayout } = await import("./layout");
    const html = renderToStaticMarkup(
      <RootLayout params={Promise.resolve({})}>
        <p>page content</p>
      </RootLayout>,
    );
    expect(html).toMatch(/^<html lang="en"/);
    expect(html).toContain("font-inter");
    expect(html).toContain("font-geist-mono");
    expect(html).toContain("<p>page content</p>");
  });
});
