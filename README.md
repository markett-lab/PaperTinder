# PaperTinder

A lightweight desktop app for screening academic papers in systematic reviews. Swipe through titles and abstracts using arrow keys — like Tinder, but for papers.

![Python](https://img.shields.io/badge/python-3.7+-blue)
![No Dependencies](https://img.shields.io/badge/dependencies-none-green)

## How it works

1. Open a CSV file containing your search results
2. Each paper is shown as a card: **title**, **abstract**, **year**, and **journal**
3. Press **right arrow** to include, **left arrow** to exclude
4. Results are saved to a new CSV with a `screened` column (1 = included, 0 = excluded)

## Requirements

- Python 3.7+
- tkinter (included with Python on macOS and Windows; on Linux: `sudo apt install python3-tk`)

No other dependencies — just the standard library.

## Usage

```bash
# Open file dialog
python3 papertinder.py

# Or pass a CSV directly
python3 papertinder.py /path/to/your/papers.csv
```

On macOS, you can also drag a CSV file onto `PaperTinder.command` in Finder.

## CSV format

Your CSV must contain these columns (case-insensitive):

| Column     | Description              |
|------------|--------------------------|
| `Title`    | Paper title              |
| `Abstract` | Paper abstract           |
| `Year`     | Publication year         |
| `Journal`  | Journal name             |

Any additional columns are preserved in the output. The app auto-detects delimiters (`,`, `;`, `\t`, `|`) and common encodings.

## Features

- **Resume screening** — if the output CSV already has a `screened` column, the app picks up where you left off
- **Undo** — press `Cmd+Z` (macOS) to go back one paper
- **Save anytime** — press `Cmd+S` or click "Save & Quit"
- **Robust CSV parsing** — handles semicolons, tabs, CRLF line endings, BOM markers, and various encodings

## Output

Results are saved to `<original_filename>_screened.csv` in the same directory as the input file.
