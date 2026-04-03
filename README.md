# Sentence Autocomplete Engine

A high-performance autocomplete system that indexes a corpus of text files and returns ranked sentence completions in real time — with tolerance for spelling errors.

Built as part of the **Google Project** during the [ExcellenTeam](https://www.excellenteam.co.il/) program by Startup Nation Central.

## How It Works

The system operates in two phases:

### 1. Offline — Indexing

On startup, the engine scans a directory of text files, normalizes every sentence, and builds two data structures in memory:

- **Sentence Store**: A list of tuples `(file_path, line_number, original_text, normalized_text)` — each entry gets a unique integer ID by its position in the list.
- **Inverted Index**: A `dict[str, set[int]]` mapping every normalized word to the set of sentence IDs that contain it. Uses `set` for O(1) membership checks and fast intersection.

```
                ┌──────────────┐
  Text Files ──▶│  Normalize   │──▶ Sentence Store (list)
                │  & Tokenize  │──▶ Inverted Index (dict → set)
                └──────────────┘
```

### 2. Online — Search & Completion

When the user types a query, the engine:

1. **Normalizes** the input (lowercase, strip punctuation, tokenize).
2. **Phase 1 — Exact match**: Intersects the inverted index sets for each query word. For every candidate sentence in the intersection, checks whether the full normalized query appears as a substring. Scores perfect matches at `2 × input_length`.
3. **Phase 2 — Fuzzy match** (if fewer than 5 results): For each word in the query, generates all **1-edit-distance variations** (substitutions, deletions, insertions). Looks up each variation in the inverted index and scores matches with position-dependent penalties.
4. Returns the **top 5** results sorted by score (descending), then alphabetically.

```
  User Input
      │
      ▼
  ┌────────────────┐     ┌──────────────────┐
  │ Exact Match    │────▶│ Score & Rank     │──▶ Top 5 Results
  │ (set intersect)│     │ (2 × len base)   │
  └────────────────┘     └──────────────────┘
      │ < 5 results?
      ▼
  ┌────────────────┐
  │ Fuzzy Match    │──── generate 1-edit variations per word
  │ (typo tolerant)│     look up in inverted index
  └────────────────┘     score with penalties
```

## Scoring System

| Match Type    | Score Formula                         | Example (input length = 10) |
|---------------|---------------------------------------|-----------------------------|
| Perfect       | `2 × length`                          | 20                          |
| Substitution  | `2 × length − penalty(position)`      | 15–19                       |
| Deletion      | `2 × length − penalty(position)`      | 12–18                       |
| Insertion     | `2 × length − penalty(position)`      | 12–18                       |

Errors at earlier positions in the input are penalized more heavily — the intuition being that the first characters of a query carry more signal than later ones.

## Project Structure

```
sentence-completion/
├── run_app.py            # Interactive REPL — entry point
├── build_index.py        # Offline indexing: file traversal → sentence store + inverted index
├── get_completions.py    # Online search: exact match → fuzzy match → ranked results
├── scoring.py            # Scoring engine with position-dependent penalties
├── indexing_logic.py     # Helpers: add to sentence store, update inverted index
├── normalize_text.py     # Text normalization: lowercase, strip punctuation, tokenize
├── dir_traversal.py      # Recursive directory walker for .txt files
├── data_structure.py     # AutoCompleteData dataclass (sentence, source, offset, score)
└── .gitignore
```

## Key Design Decisions

- **Inverted index with sets** rather than lists — enables O(1) membership testing and efficient `set.intersection()` across query words, keeping exact-match lookups fast even on large corpora.
- **Word-level fuzzy matching** instead of full-sentence edit distance — generates variations per word and checks the inverted index, avoiding the combinatorial explosion of comparing every sentence character-by-character.
- **Stop-word filtering** (`a`, `an`, `the`, `is`, ...) — skips fuzzy variation generation for common words that would produce too many false-positive candidates.
- **Deduplication via processed ID set** — prevents the same sentence from appearing multiple times across the exact and fuzzy phases.
- **Position-dependent penalties** — errors at the start of the input are penalized more than errors later, reflecting how autocomplete users type queries.

## Usage

### Prerequisites

- Python 3.7+
- A corpus of `.txt` files in a directory (e.g., `students_materials/Archive/`)

### Run

```bash
python run_app.py
```

The engine will index the corpus on startup (progress is printed to stdout), then drop into an interactive prompt:

```
--- Setup complete. You can now search. ---
Enter your search query (or '#' to reset, Enter to exit): the quick br

--- Top 5 Completions ---
1. The quick brown fox jumps over the lazy dog (Score: 24)
   Source: Archive/animals.txt, Line: 42
```

Type `#` to reset the current search or press Enter to exit.

## Performance Considerations

- Indexing is I/O-bound — the engine reads every file once and builds structures in memory. Progress is logged every 100 files.
- Exact-match queries resolve in O(k) set intersections where k = number of query words.
- Fuzzy matching is bounded by `MAX_WORD_LEN_FOR_TYPO = 15` to prevent variation explosion on long words.
- The inverted index is converted from `set → list` after indexing is complete to reduce memory overhead during the online phase.

## Built With

- **Python** — standard library only (no external dependencies)
- `dataclasses` — typed result container
- `collections.defaultdict` — inverted index construction
- `re` — text normalization

## Context

This project was developed as part of the **ExcellenTeam Academy Program** by Startup Nation Central — an intensive bootcamp focused on industry-level programming, mentored by developers from leading Israeli tech companies. The project simulates a Google-style autocomplete system with constraints on memory usage and response time.
