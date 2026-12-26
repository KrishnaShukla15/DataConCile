# DataConCile

Compare two lists of references without losing repeated or missing IDs. Try the built-in example first. The two A7 entries on the left make the single A7 on the right ambiguous.

Run with Python 3.11:

    pip install -r requirements.txt
    streamlit run app.py

Or run `docker build -t dataconcile .` then `docker run --rm -p 127.0.0.1:8501:8501 dataconcile` and open http://localhost:8501.

Choose a text key from each CSV or first XLSX sheet. Row numbers start at 1 after the header. Check that punctuation is insignificant for your IDs before accepting normalized matches. The export compares keys only.

Similarity is 100 × (1 − Levenshtein distance / longer key length). Only the closest suggestion is shown per left row. Ties use the first candidate. Multiple suggestions can reference the same right row, so do not count them as matches. Disable suggestions above 25,000 candidate pairs.

Run `python -m unittest` for the checks.
