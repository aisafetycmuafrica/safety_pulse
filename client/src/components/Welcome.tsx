// Author: Godwill Nkwain <gnyong@andrew.cmu.edu>
import { useTranslations } from "next-intl";

/** Placeholder landing content shown while the app is being built. */
export function Welcome() {
  const t = useTranslations("Welcome");
  return (
    <main className="mx-auto flex w-full max-w-2xl flex-1 flex-col justify-center gap-4 px-6 py-24">
      <h1 className="text-4xl font-semibold tracking-tight">{t("title")}</h1>
      <p className="text-xl text-muted-foreground">{t("tagline")}</p>
      <p className="text-base">{t("status")}</p>
    </main>
  );
}
