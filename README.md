# DataConCile

[Open the Streamlit demo](https://dataconcile-imkrish.streamlit.app/)

Compare two lists of references without losing repeated or missing IDs. Try the built-in example first. The two A7 entries on the left make the single A7 on the right ambiguous.

Run with Python 3.11:

    pip install -r requirements.txt
    streamlit run app.py

Or run `docker build -t dataconcile .` then `docker run --rm -p 127.0.0.1:8501:8501 dataconcile` and open http://localhost:8501.

Choose a text key from each CSV or first XLSX sheet. Row numbers start at 1 after the header. Check that punctuation is insignificant for your IDs before accepting normalized matches. The export compares keys only.

Similarity is 100 × (1 − Levenshtein distance / longer key length). Only the closest suggestion is shown per left row. Ties use the first candidate. Multiple suggestions can reference the same right row, so do not count them as matches. Disable suggestions above 25,000 candidate pairs.

Run `python -m unittest` for the checks.

## Review close matches

Use the sample CSVs in Source files or try the built-in example. At 70%, accepting Krishna ↔ Krishan changes the match rate from 2/7 to 3/7. Exact, normalized and manually accepted pairs count towards that rate. Missing and duplicate rows remain in the denominator. A B row can be accepted once.

Reject keeps a record of the candidate without pairing it. Undo returns it to pending. Download the report before changing inputs, changing the threshold or closing the session. Decisions are temporary.


## Browser checks

On each push, GitHub Actions starts Streamlit and exercises the demo in Chrome at 1440 and 390 pixels. Open the run under Actions and download **browser-previews** for the screenshots (retained for seven days). They use the bundled demo, never your local files.
