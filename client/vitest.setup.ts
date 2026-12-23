// Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

afterEach(() => {
  cleanup();
});
