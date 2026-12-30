# authentic-human-writing

An agent skill for drafting and rewriting prose in **English**, **French** or both, so that it reads as specific, original and idiomatic. It keeps facts, citations and meaning intact.

It is a writing skill, not a detector-evasion tool. It makes no promise about any detector's score, and you remain responsible for any disclosure your school, publisher or employer requires.

## Install

Copy the whole `authentic-human-writing/` folder; keep its name.

| Agent | Where |
|---|---|
| Claude Code | `~/.claude/skills/` (all projects) or `.claude/skills/` (one project) |
| Claude app | Upload the zip in the skills settings |
| Codex, Cursor, Antigravity and others | The skills folder given in that tool's documentation; locations change between versions |
| No skill support | Paste the block from [references/portable-prompt.md](references/portable-prompt.md) |

An agent that can read files but has no skill system can simply be told: "Read `authentic-human-writing/SKILL.md` and follow it."

## Use

- "Rewrite this so it doesn't sound like AI. Keep every figure."
- "Draft a blog post from these notes. Here are two posts of mine for the voice."
- « Réécris ce courriel de façon naturelle, en vouvoyant. »
- « Ce texte sonne traduit de l'anglais : corrige les calques, sans toucher aux chiffres. »

## Audit script (optional)

Python 3.8+, no dependencies.

```bash
python3 scripts/style_audit.py draft.md --genre essay
python3 scripts/style_audit.py note.md --lang fr --genre email --fr-typo
python3 scripts/style_audit.py before.md after.md --compare --genre technical
python3 scripts/style_audit.py examples/fr-before-after-essay.md --section both --genre essay
```

It reports rhythm, repetition, clichés, calques and French typography, with line numbers. These are hints for an editor, **not an AI-detector verdict**. Thresholds are rules of thumb. Passive and nominalization counts are approximate. The script can't judge accuracy, and that matters most.

To see why it isn't a verdict: in testing, most of the Gettysburg Address raised three signals and the opening of Maupassant's *La Parure* raised one. Some rewrites in `examples/` also keep a signal, on purpose.

## Contents

- [SKILL.md](SKILL.md): the workflow
- [references/](references/): style guides and tell catalogs (EN, FR), editing playbook, research notes, portable prompt
- [scripts/style_audit.py](scripts/style_audit.py): diagnostics
- [examples/](examples/): six before/after pairs with commentary

## En bref (français)

Cette compétence aide un agent à rédiger ou à réécrire en français et en anglais, sans clichés, calques ni plans tout faits, et sans rien inventer. Le français a ses propres règles : registre, *tu/vous*, anglicismes, typographie de France ou du Québec.

**Installation :** copier le dossier dans celui des compétences de votre agent (pour Claude Code, `~/.claude/skills/`), ou coller le texte de [portable-prompt.md](references/portable-prompt.md).

**Limites :** aucun texte n'est garanti « indétectable », et le script donne des indices de style, pas un verdict. Respectez les règles de transparence qui s'appliquent à vous.
