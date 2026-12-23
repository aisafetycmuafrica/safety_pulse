// Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
import { getRequestConfig } from "next-intl/server";

/** The only locale for now; French follows (DESIGN.md section 7). */
export const DEFAULT_LOCALE = "en";

/** Loads the messages for each request. No locale routing yet: every page is English. */
export default getRequestConfig(async () => ({
  locale: DEFAULT_LOCALE,
  messages: (await import(`../../messages/${DEFAULT_LOCALE}.json`)).default,
}));
