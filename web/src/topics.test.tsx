// Themen einer Person in der Web-UI (Spec 005, AK-25.4, AK-25.6).
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "./App";
import { DETECTED_ANSWER, NO_VOTES, TOPICS, apiMock } from "./test/fixtures";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

async function ask(
  question = "Was sagte Tamara Funiciello 2025?",
  language = "de-CH",
) {
  vi.spyOn(navigator, "languages", "get").mockReturnValue([language]);
  const user = userEvent.setup();
  render(<App />);
  await user.type(screen.getByRole("textbox"), question);
  await user.click(screen.getByRole("button", { name: /^(Fragen|Demander)$/ }));
  return user;
}

function askBodies(fetchMock: ReturnType<typeof apiMock>) {
  return fetchMock.mock.calls
    .filter(([url]) => url === "/api/ask")
    .map(([, init]) => JSON.parse(String(init?.body)));
}

describe("Themenliste (AK-25.4)", () => {
  it("zeigt die Themen statt einer Antwort, mit Einleitung und Zahlen", async () => {
    vi.stubGlobal("fetch", apiMock(TOPICS));
    await ask();
    expect(
      await screen.findByRole("heading", { name: "Themen" }),
    ).toBeInTheDocument();
    expect(
      screen.getByText("Tamara Funiciello sprach 2025 zu diesen Themen:"),
    ).toBeInTheDocument();
    expect(
      screen.getByText(/2 von 17 Themen \(40 Voten\), die häufigsten zuerst\./),
    ).toBeInTheDocument();
    expect(screen.getByText("Aus der Datenbank, ohne KI")).toBeInTheDocument();
    // keine KI-Antwort, keine Quellen
    expect(screen.queryByRole("heading", { name: "Antwort" })).toBeNull();
    expect(screen.queryByText(/Die häufigsten: …/)).toBeNull();

    const budget = screen.getByRole("button", { name: /Voranschlag 2026/ });
    expect(budget).toHaveTextContent(
      "25.041 · Nationalrat · 04.12.2025–18.12.2025 · 26 Voten",
    );
    expect(screen.getByRole("button", { name: /Stalking/ })).toHaveTextContent(
      "19.433 · Nationalrat, Ständerat · 10.03.2025 · 1 Votum",
    );
    expect(budget).toHaveAccessibleDescription(
      "Wählen Sie ein Thema, um die Voten dazu zu durchsuchen.",
    );
    const links = screen.getAllByRole("link", {
      name: "Neuestes Votum auf parlament.ch",
    });
    expect(links.map((link) => link.getAttribute("href"))).toEqual([
      "https://www.parlament.ch/votum-budget",
      "https://www.parlament.ch/votum-stalking",
    ]);
    expect(screen.getByText(/Kein KI-Aufruf/)).toBeInTheDocument();
  });

  it("Klick stellt die Frage mit Person und Zeitraum als gesetzten Filtern, ohne Erkennung", async () => {
    const fetchMock = apiMock(TOPICS, {
      ...DETECTED_ANSWER,
      filters: undefined,
    });
    vi.stubGlobal("fetch", fetchMock);
    const user = await ask();
    await user.click(await screen.findByRole("button", { name: /Stalking/ }));

    expect(askBodies(fetchMock)[1]).toEqual({
      question:
        "Was sagte Tamara Funiciello zu «StGB-Tatbestände mit Stalking ergänzen»?",
      filters: {
        speaker: "Funiciello Tamara",
        date_from: "2025-01-01",
        date_to: "2025-12-31",
      },
      detect: false,
    });
    await screen.findByRole("heading", { name: "Antwort" });
    expect(
      screen.getByText(/^Gefragt:/).textContent?.replace(/\s+/g, " "),
    ).toBe(
      "Gefragt: Was sagte Tamara Funiciello zu «StGB-Tatbestände mit Stalking ergänzen»? (Voten von Funiciello Tamara, 2025)",
    );

    // zurück zur Liste, ohne neue Anfrage
    await user.click(
      screen.getByRole("button", { name: "Zurück zu den Themen" }),
    );
    expect(screen.getByRole("heading", { name: "Themen" })).toBeInTheDocument();
    expect(screen.queryByText(/^Gefragt:/)).toBeNull();
    expect(askBodies(fetchMock)).toHaveLength(2);
  });

  it("per Tastatur bedienbar", async () => {
    const fetchMock = apiMock(TOPICS, DETECTED_ANSWER);
    vi.stubGlobal("fetch", fetchMock);
    const user = await ask();
    const budget = await screen.findByRole("button", { name: /Voranschlag/ });
    budget.focus();
    await user.keyboard("{Tab}");
    expect(
      screen.getAllByRole("link", {
        name: "Neuestes Votum auf parlament.ch",
      })[0],
    ).toHaveFocus();
    await user.keyboard("{Tab}");
    expect(screen.getByRole("button", { name: /Stalking/ })).toHaveFocus();
    await user.keyboard("{Enter}");
    expect(askBodies(fetchMock)[1].question).toContain("Stalking");
    const back = await screen.findByRole("button", {
      name: "Zurück zu den Themen",
    });
    back.focus();
    await user.keyboard("{Enter}");
    expect(screen.getByRole("heading", { name: "Themen" })).toBeInTheDocument();
  });

  it("eine neue Frage verwirft den Weg zurück", async () => {
    vi.stubGlobal("fetch", apiMock(TOPICS, DETECTED_ANSWER, DETECTED_ANSWER));
    const user = await ask();
    await user.click(await screen.findByRole("button", { name: /Stalking/ }));
    await screen.findByRole("button", { name: "Zurück zu den Themen" });
    await user.click(screen.getByRole("button", { name: "Fragen" }));
    await screen.findByRole("heading", { name: "Antwort" });
    expect(
      screen.queryByRole("button", { name: "Zurück zu den Themen" }),
    ).toBeNull();
  });

  it("auf Französisch", async () => {
    const fetchMock = apiMock(
      { ...TOPICS, total_topics: 2, total_votes: 27 },
      DETECTED_ANSWER,
    );
    vi.stubGlobal("fetch", fetchMock);
    const user = await ask("Qu'a dit Tamara Funiciello en 2025 ?", "fr-CH");
    expect(
      await screen.findByRole("heading", { name: "Sujets" }),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        "Tamara Funiciello a pris la parole en 2025 sur ces sujets :",
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText(/2 sujets, 27 interventions\./),
    ).toBeInTheDocument();
    const stalking = screen.getByRole("button", { name: /Stalking/ });
    expect(stalking).toHaveTextContent(
      "19.433 · Conseil national, Conseil des Etats · 10.03.2025 · 1 intervention",
    );
    await user.click(stalking);
    expect(askBodies(fetchMock)[1].question).toBe(
      "Qu’a dit Tamara Funiciello sur « StGB-Tatbestände mit Stalking ergänzen » ?",
    );
    expect(
      await screen.findByRole("button", { name: "Retour aux sujets" }),
    ).toBeInTheDocument();
  });
});

describe("keine Voten im Zeitraum (AK-25.6)", () => {
  it("nennt den Zeitraum der Voten im Korpus", async () => {
    vi.stubGlobal("fetch", apiMock(NO_VOTES));
    await ask("Was sagte Alain Berset 2025?");
    const heading = await screen.findByRole("heading", {
      name: "Keine Voten in diesem Zeitraum",
    });
    const box = heading.closest("section") as HTMLElement;
    expect(
      within(box).getByText(
        "Alain Berset hat 2025 nicht gesprochen. Die Voten von Alain Berset im Korpus reichen vom 4. Dezember 2019 bis 21. Dezember 2023.",
      ),
    ).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: /Neuestes Votum/ })).toBeNull();
  });

  it("auf Französisch", async () => {
    vi.stubGlobal("fetch", apiMock(NO_VOTES));
    await ask("Qu'a dit Alain Berset en 2025 ?", "fr-CH");
    expect(
      await screen.findByText(
        "Alain Berset n’a pas pris la parole en 2025. Les interventions d’Alain Berset dans le corpus vont du 4 décembre 2019 au 21 décembre 2023.",
      ),
    ).toBeInTheDocument();
  });

  it("ohne Voten im Korpus", async () => {
    vi.stubGlobal("fetch", apiMock({ ...NO_VOTES, speaker_span: null }));
    await ask("Was sagte Alain Berset 2025?");
    expect(
      await screen.findByText(
        "Im Korpus gibt es keine Voten von Alain Berset.",
      ),
    ).toBeInTheDocument();
  });
});
