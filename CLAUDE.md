# Brainstorming: Halal-Kurzserien und Erklärvideos für TikTok

Ziel sind fesselnde Fortsetzungsserien (Familiendrama, 9:16) mit Zuschauer-Abstimmung, halal umgesetzt, dazu Erklärvideos.
Analysen und Entscheidungsgrundlagen liegen in `analysen/`.

## Einstieg

- Jede Serie, Folge, Karte, jedes Thumbnail und jedes Erklärvideo läuft über den Skill **`halal-serie`** (`.claude/skills/halal-serie/SKILL.md`).
- `references/halal-richtlinie.md` ist Pflicht, für Drehbuch, Bild, Ton und Text.
- Offene Entscheidungen des Nutzers (Musik, Positionierung, Strenge) stehen dort als Standard. Nicht stillschweigend ändern.

## Öffentliches Repo

- Keine API-Keys, keine Medien (Bilder, Clips, Audio; siehe `.gitignore`), keine personenbezogenen Daten.
- Kein fremdes Material, also auch keine Frames aus analysierten Fremdvideos.
- Keys in Cloud-Sitzungen nur über die Credential-Anfrage, nie in Dateien.

## Mitgelieferte Skills

Alle unter MIT-Lizenz, je mit `LICENSE`. Kopiert und gekürzt am 01.12.2026:

| Skill | Upstream | Commit | Gekürzt um |
|---|---|---|---|
| `vox-explainer` | github.com/CK42BB/vox-explainer-skill | 7003225 | nichts |
| `bang-motion` | github.com/bangtutorial/bang-motion | c1aa65e | `docs/gallery` (README-Bilder fehlen daher) |
| `claude-drawing` | github.com/cloveric/claude-drawing-skill | 6af36dc | Beispielbilder und GIFs, `docs/thumbs`. Original-SKILL.md (720 KB) ist jetzt `REFERENCE.md`, neue Kurz-SKILL.md mit ASCII-Namen |

**Aktualisieren:** Upstream neu klonen und dieselben Kürzungen anwenden. Die Anpassungen für dieses Projekt stehen nur in `halal-serie`, nie in den Fremd-Skills.

## Bewusst nicht übernommen

- **REA** (`npm i -g rea-agents`): analysiert Programme und Apps, keine Videos.
- **Ruflo-Kreativ-Skills** (copywriting, creative-director, brandkit): liegen im Repo `23mta23-cpu/Ruflo` und werden bei Bedarf von dort geholt.
