// Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
import { render, screen } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import { describe, expect, it } from "vitest";

import messages from "../../messages/en.json";
import { Welcome } from "./Welcome";

function renderWelcome() {
  return render(
    <NextIntlClientProvider locale="en" messages={messages}>
      <Welcome />
    </NextIntlClientProvider>,
  );
}

describe("Welcome", () => {
  it("renders the product name as the page heading", () => {
    renderWelcome();
    expect(screen.getByRole("heading", { level: 1, name: "SafetyPulse" })).toBeInTheDocument();
  });

  it("shows the tagline and status text from the English messages", () => {
    renderWelcome();
    expect(screen.getByText(messages.Welcome.tagline)).toBeInTheDocument();
    expect(screen.getByText(messages.Welcome.status)).toBeInTheDocument();
  });
});
