import { useId } from "react";
import type { AskResponse, Topic } from "../api";
import {
  dateSpan,
  displayName,
  longDate,
  periodPhrase,
  usageLine,
} from "../format";
import { useI18n } from "../i18n/LanguageProvider";
import { ArrowIcon, ExternalIcon } from "./icons";

interface Props {
  result: AskResponse;
  /** Frage zu einem Thema stellen, mit Person und Zeitraum als gesetzten Filtern (AK-25.4). */
  onAsk: (question: string) => void;
}

/** Themen einer Person statt einer Antwort (Spec 005, AK-25.4, AK-25.6). Die Texte entstehen
 * hier aus den strukturierten Feldern, damit sie mit der Sprache der Oberfläche wechseln. */
export function TopicList({ result, onAsk }: Props) {
  const { t } = useI18n();
  const id = useId();
  const applied = result.filters?.applied;
  const name = displayName(applied?.speaker ?? "");
  const period = periodPhrase(applied?.date_from, applied?.date_to, t);
  const topics = result.topics ?? [];
  const usage = result.usage && (
    <p className="mt-3 text-xs text-muted">{usageLine(result.usage, t)}</p>
  );

  if (topics.length === 0) {
    const span = result.speaker_span;
    return (
      <section
        aria-live="polite"
        className="rounded-2xl border border-warn-border bg-warn-bg p-5"
      >
        <h2 className="font-display text-lg font-extrabold">
          {t.topics.noneTitle}
        </h2>
        <p className="mt-2">
          {span
            ? `${t.topics.none(name, period)} ${t.topics.span(
                name,
                longDate(span.first, t.locale),
                longDate(span.last, t.locale),
              )}`
            : t.topics.never(name)}
        </p>
        {usage}
      </section>
    );
  }

  const councils: Record<string, string> = t.councils;
  const meta = (topic: Topic) =>
    [
      topic.business_number,
      topic.councils.map((council) => councils[council] ?? council).join(", "),
      dateSpan(topic.first_date, topic.last_date, t),
      t.topics.votes(topic.votes),
    ]
      .filter(Boolean)
      .join(" · ");

  return (
    <section aria-live="polite">
      <div className="flex flex-wrap items-center gap-2.5">
        <h2 className="font-display text-[22px] font-extrabold sm:text-2xl">
          {t.topics.title}
        </h2>
        <span className="rounded-full bg-surface-2 px-2.5 py-1 text-xs text-muted sm:text-[13px]">
          {t.topics.badge}
        </span>
      </div>
      <p className="mt-3 text-[17px] leading-relaxed sm:mt-4 sm:text-lg">
        {t.topics.intro(name, period)}
      </p>
      <p className="mt-1 text-sm text-muted">
        {t.topics.count(
          topics.length,
          result.total_topics ?? topics.length,
          result.total_votes ?? 0,
        )}{" "}
        <span id={`${id}-hint`}>{t.topics.hint}</span>
      </p>
      <ul className="mt-4 space-y-3">
        {topics.map((topic) => (
          <li
            key={topic.business_number}
            className="rounded-2xl border border-border bg-surface hover:border-primary"
          >
            <button
              type="button"
              aria-describedby={`${id}-hint`}
              className="flex w-full items-start gap-3 rounded-2xl p-4 pb-2 text-left sm:p-[18px] sm:pb-2"
              onClick={() => onAsk(t.topics.question(name, topic.title))}
            >
              <span className="min-w-0 flex-1">
                <span className="block font-semibold">{topic.title}</span>
                <span className="mt-0.5 block text-sm text-muted">
                  {meta(topic)}
                </span>
              </span>
              <span className="mt-0.5 text-accent-text">
                <ArrowIcon />
              </span>
            </button>
            <a
              href={topic.url}
              target="_blank"
              rel="noreferrer"
              className="mx-4 mb-2 inline-flex min-h-11 items-center gap-1.5 text-sm font-semibold text-accent-text hover:underline sm:mx-[18px] sm:min-h-8 sm:pointer-coarse:min-h-11"
            >
              {t.topics.latest}
              <ExternalIcon />
            </a>
          </li>
        ))}
      </ul>
      {usage}
    </section>
  );
}
