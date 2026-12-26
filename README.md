# DataConCile

[Open the Streamlit demo](https://dataconcile-imkrish.streamlit.app/)

In the built-in example, `A7` appears twice in one file and once in the other. Which row should match? DataConCile flags all three rows for review instead of guessing.

## Run locally

With Python 3.11

    pip install -r requirements.txt
    streamlit run app.py

Or run `docker build -t dataconcile .` then `docker run --rm -p 127.0.0.1:8501:8501 dataconcile` and open http://localhost:8501.

## How matching works

Choose an ID column in each file. For Excel files, the app reads the first sheet. Row numbers start at 1 after the header. DataConCile ignores case, spaces, hyphens, dots and underscores when it normalizes IDs. For example, `Inv-002` matches `INV002`. Check that these differences are safe to ignore in your data. The export compares keys only.

Similarity is 100 × (1 − Levenshtein distance / longer key length). Only the closest suggestion is shown per left row. Ties use the first candidate. Multiple suggestions can reference the same right row, so do not count them as matches. Disable suggestions above 25,000 candidate pairs.

## Review close matches

**Built-in example** — Leave both upload fields empty and set the minimum similarity to 70%. Accept the suggestion `Krishna` ↔ `Krishan`. The match rate for A goes from 2/7 to 3/7.

**Downloadable CSVs** — The files under **Source files** contain a different set of IDs. Upload both files to try an exact match (`INV-101`), a normalized match (`INV-102` and `inv102`) and a duplicate (`INV-103`).

 Exact, normalized and manually accepted pairs count towards that rate. The total includes all seven rows in A, even those with missing or duplicate IDs. You can accept each row in B only once.

Reject keeps a record of the candidate without pairing it. Undo returns it to pending. Download the report before changing inputs, changing the threshold or closing the session. Decisions are temporary.

Run `python -m unittest` to check the matching logic. The `browser-previews` artifact in GitHub Actions shows the sample report at desktop and phone widths.
