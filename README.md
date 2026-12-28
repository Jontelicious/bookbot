# BookBot

![Illustrated vintage amber terminal with books and character-frequency imagery](assets/social-preview.jpg)

**Read. Count. Analyze.**

BookBot is my first [Boot.dev](https://www.boot.dev/) project! A small Python command-line program that reads a local plain-text file and reports its word count and character frequencies. It explores file handling, dictionaries, sorting and basic text processing without third-party dependencies.

[Quick start](#quick-start) · [Example](#example) · [Implementation](#implementation) · [Tests](#tests)

The cover is illustrative artwork, not a screenshot of the command-line output.

## Quick start

Requires Git and Python 3. From a terminal:

```sh
git clone https://github.com/Jontelicious/bookbot.git
cd bookbot
python3 main.py /path/to/book.txt
```

Replace `/path/to/book.txt` with an existing plain-text file. No external Python packages or network access are required to analyze a local file.

BookBot reads input as UTF-8 with `utf-8-sig`, which skips an optional leading byte-order mark (BOM). Decoding is strict: invalid UTF-8 produces an error.

A successful run prints the report to stdout and exits with status `0`. If you supply the wrong number of arguments, an unreadable path (including a missing file or directory), or invalid UTF-8, BookBot writes a diagnostic to stderr and exits with status `1` without printing a report.

## Example

Create a temporary text file and analyze it:

```sh
sample=$(mktemp)
printf 'Hello hello\n' > "$sample"
python3 main.py "$sample"
```

Example output (the temporary filename varies):

```text
============ BOOKBOT ============
Analyzing book found at /tmp/example...
----------- Word Count ----------
Found 2 total words
--------- Character Count -------
l: 4
h: 2
e: 2
o: 2
============= END ===============
```

Remove the temporary sample when finished with `rm -- "$sample"`.

### Text analysis and input validation

![Actual BookBot terminal output showing word counts, character frequencies and rejection of invalid UTF-8 input](assets/demo-terminal.png)

This capture shows an actual run using original synthetic text, followed by an intentionally invalid UTF-8 input containing a truncated byte-order mark. BookBot successfully analyzes the valid text and rejects the invalid input with an error diagnostic and exit status 1.

Run these commands from the repository root:

```sh
demo=$(mktemp -d)
printf 'Build. Test. Verify.\nBuild with care. Test with purpose.\n' > "$demo/sample.txt"
printf '\357\273' > "$demo/invalid.txt"

python3 main.py "$demo/sample.txt"
python3 main.py "$demo/invalid.txt"
printf 'Exit status: %s\n' "$?"

rm -- "$demo/sample.txt" "$demo/invalid.txt"
rmdir -- "$demo"
```

The successful report contains nine words. The second invocation is intentionally expected to fail.

## Implementation

| File | Responsibility |
| --- | --- |
| [`main.py`](main.py) | Argument validation, reading the input file and printing the report |
| [`stats.py`](stats.py) | Word counting, lowercase character frequency calculation and sorting |

Word counts use Python's whitespace splitting, so punctuation does not split a word. BookBot lowercases each input character individually and counts the resulting strings, including whitespace, punctuation and digits. The report shows only entries that pass `str.isalpha()`, in descending frequency. Ties follow the order in which the entries first appeared. BookBot does not normalize or casefold Unicode.

## Tests

Run the standard-library regression suite from the repository root:

```sh
python3 -m unittest discover -v
```

## Project status

BookBot is an introductory learning project with basic text analysis. It reads the entire file into memory, so memory use grows with input size. It does not detect encodings or stream large files.

## Attribution and licensing

This project originated as a guided learning project from [Boot.dev](https://www.boot.dev/). I wrote most of the implementation while following the course. The repository may also contain course-provided code snippets, tests and supporting functions.

Subsequent development has focused on strict UTF-8 validation, command-line error handling, import safety and regression tests while preserving the original text-analysis behavior.

No repository-wide open-source license is granted. Third-party and course-provided material remains subject to its respective rights and terms.

Part of my [GitHub project collection](https://github.com/Jontelicious).
