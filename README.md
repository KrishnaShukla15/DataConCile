# DataConCile

[Try the sample files](https://dataconcile-imkrish.streamlit.app/)

DataConCile compares IDs in two CSV or Excel files. It shows which IDs match, which are missing and which need a decision. The Excel report includes the IDs, row numbers and review results. Other columns are outside the comparison.

## Try it without uploading anything

Leave both uploads empty and set **Minimum similarity** to 70%.

- `Inv-002` matches `INV002` after formatting differences are removed.
- `A7` appears twice in one file and once in the other. All three rows need review because there is no unique pair.
- Accept the suggested pair `Krishna` and `Krishan`. The match count for file A goes from 2 of 7 to 3 of 7. Missing and duplicate IDs still count toward the total.

**Download the report before changing files, changing the threshold or closing the session.** Review decisions are temporary.

## Compare your own files

Choose one ID column per file. Excel imports use the first sheet. Row 1 is the first row after the header. The downloadable examples under **Source files** use a different set of invoice IDs from the built-in example.

The [matching code](matching.py) ignores case, spaces, hyphens, dots and underscores. Check whether those differences matter for your IDs before relying on a match.

For unmatched IDs, the app suggests the closest spelling using Levenshtein distance. One edit in a five-character ID gives a similarity score of 80%. Ties go to the first candidate. Several rows can suggest the same ID, but you can accept it only once. **Reject** records your decision and **Undo** returns the suggestion to pending.

Suggestions skip IDs longer than 50 characters after cleanup. Above 25,000 candidate pairs, disable suggestions or use smaller batches.

## Run locally

With Python 3.11, run

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

For Docker, run `docker build -t dataconcile .` and then `docker run --rm -p 127.0.0.1:8501:8501 dataconcile`. Open http://localhost:8501.

Run `python -m unittest` to check the matching logic. GitHub Actions saves desktop and phone screenshots in the `browser-previews` artifact.
