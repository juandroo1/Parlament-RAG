import { useState } from "react";
import {
  ask,
  buildRequest,
  filtersFrom,
  type AskResponse,
  type Filters,
} from "./api";
import { Answer } from "./components/Answer";
import { AskForm } from "./components/AskForm";
import { DetectedFilters } from "./components/DetectedFilters";
import { Footer } from "./components/Footer";
import { Header } from "./components/Header";
import { periodLabel } from "./format";
import { ArrowIcon } from "./components/icons";
import { TopicList } from "./components/TopicList";
import { errorText } from "./i18n/errors";
import { LanguageProvider, useI18n } from "./i18n/LanguageProvider";

/** Eine Anfrage, so wie sie gestellt wurde (für «Filter entfernen» und «Person wählen»). */
interface Asked {
  question: string;
  filters: Filters;
  detect: boolean;
}

/** Fertige Antwort samt Anfrage. */
interface Done {
  result: AskResponse;
  asked: Asked;
}

/** Nach einem Klick auf ein Thema: die Themenliste, zu der «Zurück» führt (Spec 005). */
interface FromTopics {
  topics?: Done;
}

type State =
  | { status: "idle" }
  | ({ status: "loading" } & FromTopics)
  | ({ status: "done" } & Done & FromTopics)
  | ({ status: "error"; error: unknown } & FromTopics);

export default function App() {
  return (
    <LanguageProvider>
      <Page />
    </LanguageProvider>
  );
}

function Page() {
  const { t } = useI18n();
  const [state, setState] = useState<State>({ status: "idle" });

  const run = async (asked: Asked, topics?: Done) => {
    setState({ status: "loading", topics });
    try {
      const result = await ask(
        buildRequest(asked.question, asked.filters, asked.detect),
      );
      setState({ status: "done", result, asked, topics });
    } catch (error) {
      // Die Meldung entsteht erst beim Anzeigen, damit sie beim Sprachwechsel mitwechselt.
      setState({ status: "error", error, topics });
    }
  };

  const submit = (question: string, filters: Filters) =>
    run({ question, filters, detect: true });

  // Erkannte Filter entfernen: neu fragen mit den übrigen angewandten Filtern als gesetzte
  // Filter und ohne Erkennung, sonst würde der entfernte Filter wieder erkannt (AK-17.5).
  const removeDetected = (keys: (keyof Filters)[]) => {
    if (state.status !== "done") return;
    const { result, asked } = state;
    const filters = result.filters
      ? filtersFrom(result.filters.applied, keys)
      : asked.filters;
    void run({ question: asked.question, filters, detect: false });
  };

  // Mehrdeutiger Name: mit der gewählten Person als gesetztem Filter neu fragen (AK-17.3).
  const chooseSpeaker = (name: string) => {
    if (state.status !== "done") return;
    const { asked } = state;
    void run({ ...asked, filters: { ...asked.filters, speaker: name } });
  };

  // Klick auf ein Thema (AK-25.4): mit allen angewandten Filtern als gesetzten Filtern und ohne
  // Erkennung, sonst würde eine Jahreszahl im Titel («Voranschlag 2026») als Zeitraum erkannt.
  const askTopic = (question: string) => {
    if (state.status !== "done") return;
    const { result, asked } = state;
    const filters = result.filters
      ? filtersFrom(result.filters.applied)
      : asked.filters;
    void run({ question, filters, detect: false }, { result, asked });
  };

  // Person und Zeitraum der Frage zu einem Thema; sie gehen als gesetzte Filter mit und
  // erscheinen deshalb nicht in «Gesucht in».
  const askedFilters = (filters: Filters) =>
    [
      filters.speaker ? t.detected.speaker(filters.speaker) : "",
      periodLabel(filters.date_from ?? null, filters.date_to ?? null, t),
    ]
      .filter(Boolean)
      .join(", ");

  const topics = state.status === "idle" ? undefined : state.topics;
  const fromTopics = topics && (
    <div className="mb-6 space-y-2 text-sm">
      <button
        type="button"
        className="inline-flex min-h-11 items-center gap-1.5 font-semibold text-accent-text hover:underline sm:min-h-8 sm:pointer-coarse:min-h-11"
        onClick={() => setState({ status: "done", ...topics })}
      >
        <span className="rotate-180">
          <ArrowIcon />
        </span>
        {t.topics.back}
      </button>
      {state.status === "done" && (
        <p className="text-muted">
          {t.topics.asked}{" "}
          <span className="text-text">{state.asked.question}</span>
          {askedFilters(state.asked.filters) &&
            ` (${askedFilters(state.asked.filters)})`}
        </p>
      )}
    </div>
  );

  return (
    <div id="top" className="flex min-h-screen flex-col bg-bg text-text">
      <Header />

      <main className="mx-auto w-full max-w-[760px] flex-1 px-4 pb-16 sm:px-6">
        <section
          aria-labelledby="titel"
          className="pt-5 sm:pt-9 sm:text-center"
        >
          <h1
            id="titel"
            className="font-display text-[28px] leading-[1.15] font-extrabold tracking-tight sm:text-[42px]"
          >
            {t.hero.title}
          </h1>
          <p className="mt-2 text-[15px] leading-relaxed text-muted sm:mx-auto sm:mt-3.5 sm:max-w-[600px] sm:text-[17px]">
            {t.hero.lead}
          </p>
        </section>

        <AskForm loading={state.status === "loading"} onSubmit={submit} />

        <div className="mt-10 sm:mt-12">
          {fromTopics}
          {state.status === "loading" && (
            <p role="status" className="text-muted motion-safe:animate-pulse">
              {t.loading}
            </p>
          )}
          {state.status === "error" && (
            <div
              role="alert"
              className="rounded-xl border border-error-border bg-error-bg p-4 text-error-text"
            >
              {errorText(state.error, t)}
            </div>
          )}
          {state.status === "done" && (
            <>
              <DetectedFilters
                result={state.result}
                onRemove={removeDetected}
                onChoose={chooseSpeaker}
              />
              {state.result.answer_type === "topics" ? (
                <TopicList result={state.result} onAsk={askTopic} />
              ) : (
                <Answer result={state.result} />
              )}
            </>
          )}
        </div>
      </main>

      <Footer />
    </div>
  );
}
