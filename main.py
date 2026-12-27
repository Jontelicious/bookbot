import sys

from stats import get_num_words, get_chars_dict, chars_dict_to_sorted_list


def get_book_text(file_path):
    with open(file_path, "rb") as f:
        # Decode in one shot so a truncated BOM raises an error.
        text = f.read().decode("utf-8-sig", errors="strict")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]

    if len(argv) != 1:
        print("Usage: python3 main.py <path_to_book>", file=sys.stderr)
        return 1

    path_to_book = argv[0]
    try:
        file_contents = get_book_text(path_to_book)
    except UnicodeDecodeError:
        print(f"Error reading {path_to_book!r}: invalid UTF-8 text.", file=sys.stderr)
        return 1
    except OSError as error:
        reason = error.strerror or str(error)
        print(f"Error reading {path_to_book!r}: {reason}", file=sys.stderr)
        return 1

    words = get_num_words(file_contents)

    print("============ BOOKBOT ============")
    print(f"Analyzing book found at {path_to_book}...")
    print("----------- Word Count ----------")
    print(f"Found {words} total words")
    print("--------- Character Count -------")

    count = get_chars_dict(file_contents)
    char_list = chars_dict_to_sorted_list(count)

    for entry in char_list:
        char = entry["char"]
        num = entry["num"]

        if not char.isalpha():
            continue

        print(f"{char}: {num}")

    print("============= END ===============")
    return 0


if __name__ == "__main__":
    sys.exit(main())
