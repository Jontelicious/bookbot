import unittest

from stats import chars_dict_to_sorted_list, get_chars_dict, get_num_words


class TextStatisticsTests(unittest.TestCase):
    def test_word_counts(self):
        for text, expected in (
            ("", 0),
            (" \t\n", 0),
            ("one", 1),
            ("one two", 2),
            (" one \ttwo\nthree\r\nfour ", 4),
            ("hi,there 123 !", 3),
        ):
            with self.subTest(text=text):
                self.assertEqual(get_num_words(text), expected)

    def test_empty_and_whitespace_character_counts(self):
        self.assertEqual(get_chars_dict(""), {})
        self.assertEqual(chars_dict_to_sorted_list({}), [])
        self.assertEqual(get_chars_dict(" \t\n "), {" ": 2, "\t": 1, "\n": 1})

    def test_counts_mixed_case_and_nonletters(self):
        self.assertEqual(
            get_chars_dict("BbaA Éé!77"),
            {"b": 2, "a": 2, " ": 1, "é": 2, "!": 1, "7": 2},
        )

    def test_lowercases_each_character_independently(self):
        self.assertEqual(
            get_chars_dict("ΟΣİi\u0307 ßẞ Ée\u0301"),
            {
                "ο": 1,
                "σ": 1,
                "i\u0307": 1,
                "i": 1,
                "\u0307": 1,
                " ": 2,
                "ß": 2,
                "é": 1,
                "e": 1,
                "\u0301": 1,
            },
        )

    def test_sorts_descending_and_preserves_tie_order(self):
        self.assertEqual(
            chars_dict_to_sorted_list({"b": 2, "c": 1, "a": 2, "z": 3, "d": 1}),
            [
                {"char": "z", "num": 3},
                {"char": "b", "num": 2},
                {"char": "a", "num": 2},
                {"char": "c", "num": 1},
                {"char": "d", "num": 1},
            ],
        )
