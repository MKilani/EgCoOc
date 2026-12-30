# Changelog

Versions follow semantic versioning. The version lives in `VERSION` and is shown on the page.

## 0.2.0

- Position buttons (−5 to −1 and +1 to +5) sit on the same row as the selection. Clicking one opens its top-15 list with a scroll bar below.
- Two search slots: **Forms** (single forms only) and **Groups** (each group lists its member forms). A form in a group can be selected on its own, and a group selection counts all its forms.
- Group names carry their concept (e.g. `CONCEPT_57 · see`).

## 0.1.0

- First version: co-occurrence at distances 1–5 before and after a selected word, across sentence boundaries within each text.
- Several words or word groups can be selected at once.
- Slots list words as `transliteration : translation` with counts, top 15 visible and the rest scrollable.
- Clicking a co-occurring word lists the places where it occurs, with sentence transliteration and translation.
- Genre and date filters.
- Word groups from `data/word_groups.json`.
