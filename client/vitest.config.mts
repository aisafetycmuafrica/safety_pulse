// Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
import react from "@vitejs/plugin-react";
import tsconfigPaths from "vite-tsconfig-paths";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [tsconfigPaths(), react()],
  test: {
    environment: "jsdom",
    setupFiles: ["./vitest.setup.ts"],
    include: ["src/**/*.test.{ts,tsx}"],
    coverage: {
      provider: "v8",
      include: ["src/**/*.{ts,tsx}"],
      exclude: ["src/**/*.test.{ts,tsx}"],
      reporter: ["text", "text-summary"],
      // CODING_STANDARDS.md "Coverage": 80% line coverage is the CI gate.
      thresholds: { lines: 80 },
    },
  },
});
