# LEgyptian_Cooccurrence — which words occur near which

An interactive page showing which words occur at distances 1 to 5 before and after a selected word, across the whole text, with the number of attestations for each. Clicking a co-occurring word lists every place it occurs at that distance, with the sentences and their translations.

Live page: `https://<your-github-user>.github.io/LEgyptian_Cooccurrence/` (after setup below)

## What the page does

- **Selection:** pick one or more words or word groups in the centre. Several can be selected at once, and counts combine across them.
- **Slots:** the left column shows distances 5 to 1 before the selection (nearest to the centre at the bottom), and the right column shows distances 1 to 5 after. Each slot lists its words as `transliteration : translation` with their counts, most frequent first. The first 15 are visible and the rest are reached by scrolling.
- **Attestations:** clicking a word lists the places where it occurs at that distance. Each place is shown as the sentence(s) involved, with the transliteration (the two words highlighted) and the French translation.
- **Filters:** genre (from `$Genre` in the metadata) and date (from `$Date`), both applied to the counts and the attestations.

## Method

- **Distance** counts tokens in order within a text. It crosses sentence boundaries; texts are separate units, so distances never cross from one text into another.
- **Tokens** are rows with a transliteration. Lacuna markers and notes are not positions.
- **Words** are the (transliteration, French gloss) pairs used on the other site, combined by the word groups in `data/word_groups.json`, so a group such as `CONCEPT_57` counts as one word.
- **Counts** are the number of times the word occurs at that distance from a selected token.

## Repository layout

```
index.html                   generated page
src/template.html            page source (HTML, CSS, JavaScript)
data/cooc_data.json          tokens, sentence starts, translations, genres and dates
data/word_groups.json        word groups (copied from LEgyptian_Diachrony)
scripts/prepare_data.py      builds data/cooc_data.json from the raw zip archives
scripts/build.py             injects the data into the template to make index.html
.github/workflows/pages.yml  builds and deploys to GitHub Pages on each push
```

## Publish on GitHub Pages

1. Create a repository named `LEgyptian_Cooccurrence` and push this folder to its `main` branch.
2. In the repository, go to **Settings → Pages** and set **Source** to **GitHub Actions**.
3. Push any change. The workflow runs `scripts/build.py` and deploys the site.

## Rebuilding the data

Only needed if the raw archives change.

```
pip install -r requirements.txt
python scripts/prepare_data.py metadata.zip texts.zip
python scripts/build.py
```

Word groups are read from `data/word_groups.json`. To change them, edit that file (or export and import groups from the Diachrony site) and rebuild.
