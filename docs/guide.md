# Add a recipe to Hermes Lab

**English** · [Русский](guide.ru.md)

## Start with a repeatable result

Use a case you can show without sharing private data. State the task and prerequisites. Show readers what to do, what result you got and how to spot a mistake even when everything looks right. Try a case where the answer should change. Say which prompts you actually ran, on what version, and what you did not test. Never paste real chats, identifiers, private paths or credentials.

## Add the two texts and a catalog entry

Use Python 3.11+ and run `python -m pip install -r requirements.txt` in the repository root. For a working example, open `en.md` and `ru.md` in `src/recipes/check-draft/`. Compare them with the published layout in [English](https://kettarry.github.io/hermes-lab/recipe-check-draft.html) and [Russian](https://kettarry.github.io/hermes-lab/recipe-check-draft.ru.html).

1. Pick a permanent slug, for example `compare-notes`. Create `src/recipes/compare-notes/en.md` and `ru.md` in the same folder. Start each with `# Title`, a blank line and the body. The title is plain text. Use regular Markdown paragraphs, lists, tables and fenced code blocks. Use `output` on the opening fence for output readers should not run. For a copyable prompt, put `{: .say}` on the line directly below the paragraph, without a blank line. No HTML is required.
2. In `src/catalog.json`, copy one object inside the right section’s `recipes` array. Put it where the recipe should appear. Set `slug`, `checked` (editorial review date, YYYY-MM-DD), `hermes` (Hermes Agent version), `related` (another recipe’s slug) and optional `keywords` in both languages. Add a section only if needed: it has `en`, `ru` and `recipes`.
3. When linking to this recipe from another recipe, use `recipe-compare-notes.html` in both languages. The build localizes internal links and derives ordinals, search terms and page titles. Use `[{number:compare-notes}](recipe-compare-notes.html)` if a link needs a number. The permanent link never contains the number. If you cite a new source, update both `src/pages/sources/` files.

## Build and check

```sh
python src/build.py
python src/check.py
python -m unittest discover -s tests -v
python -m unittest discover -s examples -v
```

Open the files you just built in a browser: `docs/index.html` and `docs/index.ru.html`. Search for the new title, number and a command. Switch languages inside the recipe. Check the related link, copied text and both themes. Reopen an older recipe by its original address.

Stage the sources **and** generated pages, then run `make ci` with GNU Make in a clean checkout of the proposed change. The build must leave `docs/` unchanged. The checks reject stale pages; when deliberately retiring a recipe, account for both old URLs before removing its outputs. The Russian guide under `src/content/` is an archive. Edit the journal in `src/recipes/`, not the generated HTML. Markdown is trusted project content: review changes before rendering them.
