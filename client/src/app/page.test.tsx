// Author: Paola Bashige <pbashige@andrew.cmu.edu>
import { render, screen } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import { describe, expect, it } from "vitest";

import messages from "../../messages/en.json";
import HomePage from "./page";

describe("HomePage", () => {
  it("shows the welcome content", () => {
    render(
      <NextIntlClientProvider locale="en" messages={messages}>
        <HomePage />
      </NextIntlClientProvider>,
    );
    expect(screen.getByRole("heading", { level: 1, name: "SafetyPulse" })).toBeInTheDocument();
  });
});
