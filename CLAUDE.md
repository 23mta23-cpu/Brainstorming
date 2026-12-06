# Brainstorming: Halal-Kurzserien und Erklärvideos für TikTok

Ziel sind fesselnde Fortsetzungsserien auf Netflix-Niveau: modernes Deutschland, animiert, 9:16, nur Deutsch, halal, mit Zuschauer-Abstimmung. Dazu Erklärvideos.
Analysen und Entscheidungsgrundlagen liegen in `analysen/`.

## Einstieg

- Alles Produktive läuft über den Skill **`halal-serie`** (`.claude/skills/halal-serie/SKILL.md`): Serie, Folge, Karte, Thumbnail, Erklärvideo.
- Pflicht dort: `halal-richtlinie.md`, `story-standard.md`, `review-rubrik.md`.
- Entscheidungen des Nutzers (Stand 01.12.2026): nur Deutsch, moderne Welt, Hintergrundmusik erlaubt, Plot auf Netflix-Niveau, Kopftuch oder Abaya keine Pflicht (bescheidene Kleidung für alle).
- **Nutzer hat nur ein Handy, keinen PC** (01.12.2026): kein lokaler GPU-Weg, kein Remote Control. Alles läuft kostenlos in der Cloud-Sitzung. Nicht erneut nach Grafikkarte fragen.
- **Claude erzeugt die Bilder selbst, hier in der Cloud** (Nutzer, 01.12.2026): offenes Modell FLUX.2 klein 4B (Apache 2.0) auf CPU, siehe `halal-serie/SKILL.md` Weg B4. Google Flow auf dem Handy des Nutzers nur als Ausweichweg. Gezeichnete Gesichter aus Code hat der Nutzer zweimal abgelehnt.
- **Keine bezahlten Dienste oder APIs** (Nutzer, 01.12.2026). Nicht nach API-Keys fragen und kein Key-Formular öffnen, außer der Nutzer wünscht es ausdrücklich. Kostenlose Werkzeuge stehen in `halal-serie/SKILL.md`.
- **03.12.2026: realistischer CPU-Weg abgelehnt** (FLUX + FastWan 5B + MuseTalk, Test-Clip Einstellung 4): „Mund sieht komisch aus, im Hintergrund passiert nichts“. Kein weiterer Wechsel des Lippenmodells, keine Lippen-Synchronisation mehr. Vorher abgelehnt: Standbilder mit bewegtem Mund (02.12.), Animation aus Code (01.12.), stilisierter 3D-Look mit MuseTalk (02.12.). **Entscheidung 03.12.: „kostenlos hier, umgebaut“ (Fassung 3):** nie ein sichtbar sprechender Mund (Zuhörer, Telefon, von hinten, nur Augen, Stimme aus dem Off), jede Einstellung mit Kamerabewegung und Leben im Hintergrund.
- Ausgeschlossen: Cousin- und arrangierte Ehen, Clan- und Dorfklischees.
- Positionierung und Strenge sind Standardwerte, bis der Nutzer entscheidet. Nicht stillschweigend ändern.

## Öffentliches Repo

- Keine API-Keys, keine großen Medien (siehe `.gitignore`; Backup auf Google Drive), keine personenbezogenen Daten, kein fremdes Material.
- Keys in Cloud-Sitzungen nur über die Credential-Anfrage und erst nach Zustimmung des Nutzers zu den Kosten.

## Mitgelieferte Skills

Alle unter MIT-Lizenz, je mit `LICENSE`. Kopiert und gekürzt am 01.12.2026 (`cinematic-director` am 06.12.2026):

| Skill | Upstream | Commit | Gekürzt um |
|---|---|---|---|
| `vox-explainer` | github.com/CK42BB/vox-explainer-skill | 7003225 | nichts |
| `bang-motion` | github.com/bangtutorial/bang-motion | c1aa65e | `docs/gallery` |
| `claude-drawing` | github.com/cloveric/claude-drawing-skill | 6af36dc | Beispielbilder und GIFs, `docs/thumbs`. Original-SKILL.md jetzt `REFERENCE.md`, neue Kurz-SKILL.md |
| `code-animation` | github.com/JohnHeibel/ClaudeAnimationBase | 0ac8bf2 | `docs/` (Model-Sheets). Clawd gehört Anthropic, nur für Tests |
| `cinematic-director` | github.com/wuwangzhang1216/DirectorSKILL | c65ae0d | `.github`, `evals`, README, CHANGELOG, CONTRIBUTING, Lint-Konfiguration. Regie-Werkzeug (Analyse, Auflösung, Blockaden, QC mit Fehlercodes F1–F19); Projektregeln in `halal-serie` haben Vorrang |

- Die Review-Rubrik in `halal-serie` ist angelehnt an `rubric.md` aus github.com/Vincentwei1021/mg-styles-15 (MIT).
- **Aktualisieren:** Upstream neu klonen, dieselben Kürzungen anwenden. Projekt-Anpassungen nur in `halal-serie`.

## Nur verwiesen, nicht kopiert

| Repo | Warum nicht kopiert | Nutzung |
|---|---|---|
| lemomo-ai/lemo-opuscar (99 Code-Filmstile) | Dokumente unter CC BY-NC, 257 MB. Selbst gemachte Filme dürfen kommerziell genutzt werden | Als Plugin: `claude plugin marketplace add lemomo-ai/lemo-opuscar`, dann `claude plugin install lemo-opuscar@lemolab`. In Cloud-Sitzungen lädt sich der Marketplace nicht automatisch aus den Projekteinstellungen. Ausnahme: zwei Code-Dateien (MIT) aus `styles/cel-anime-80s/demo` liegen in `serien/null/anime/` (`cel.js` unverändert, `kopf.js` geändert, Commit 439b98a) |
| debpalash/VoiceStudio (lokale TTS) | AGPL, Desktop-App | Kostenlose Stimmen nur auf dem PC des Nutzers (`localhost:3900`). Diese Cloud-Sitzung erreicht das nicht |
| wide-trace/open-higgsfield | keine Lizenzdatei | Kostenlose Oberfläche für einen **bezahlten** Plattform-Key, gut für manuelle Tests |
| Leonxlnx/earshot (Geräusche aus Code) | MIT, Python-Paket | Per pip in eigenem venv installieren (siehe `halal-serie/SKILL.md`), Ausgaben frei nutzbar |
| morluto/rea | – | Analysiert Programme und Apps, keine Videos |
| Ruflo-Kreativ-Skills (`23mta23-cpu/Ruflo`) | – | Bei Bedarf von dort holen (copywriting, creative-director, brandkit) |
| every-app/open-seo, AppFlowy, OpenWhispr | – | Für die Videoproduktion nicht relevant |
