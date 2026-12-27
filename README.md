# BookBot

![Illustrated vintage amber terminal with books and character-frequency imagery](assets/social-preview.jpg)

**Read. Count. Analyze.**

BookBot is my first [Boot.dev](https://www.boot.dev/) project! A small Python command-line program that reads a local plain-text file and reports its word count and character frequencies. It explores file handling, dictionaries, sorting and basic text processing without third-party dependencies.

[Quick start](#quick-start) · [Example](#example) · [Implementation](#implementation)

The cover is illustrative artwork, not a screenshot of the command-line output.

## Quick start

Requires Git and Python 3. From a terminal:

```sh
git clone https://github.com/Jontelicious/bookbot.git
cd bookbot
python3 main.py /path/to/book.txt
```

Replace `/path/to/book.txt` with an existing plain-text file. No external Python packages or network access are required to analyze a local file.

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

## Implementation

| File | Responsibility |
| --- | --- |
| [`main.py`](main.py) | Argument validation, reading the input file and printing the report |
| [`stats.py`](stats.py) | Word counting, lowercase character frequency calculation and sorting |

Word counts use Python's whitespace splitting. Character counts are calculated after lowercasing each character; the printed report includes only alphabetic entries and orders them by descending frequency.

## Project status

An introductory learning project, not a full natural-language processing toolkit. The input is read entirely into memory using the interpreter's default text encoding. Missing or unreadable files and decoding errors are not handled with custom error messages. This presentation refresh preserves the original implementation.

Part of my [GitHub project collection](https://github.com/Jontelicious).
