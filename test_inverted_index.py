import unittest

from inverted_index import InvertedIndex


class InvertedIndexTest(unittest.TestCase):
    def test_example(self) -> None:
        index = InvertedIndex()
        index.add(1, "Hello, World!")
        index.add(2, "hello hello world python")

        self.assertEqual(index.search("hello"), [1, 2])
        self.assertEqual(index.search_and("hello", "python"), [2])

        index.delete(1)
        self.assertEqual(index.search("hello"), [2])

    def test_add_overwrites_existing_doc(self) -> None:
        index = InvertedIndex()
        index.add(1, "alpha beta")
        index.add(2, "alpha gamma")
        index.add(1, "gamma")

        self.assertEqual(index.search("alpha"), [2])
        self.assertEqual(index.search("beta"), [])
        self.assertEqual(index.search("gamma"), [1, 2])

    def test_add_after_delete_restores_doc_with_new_terms(self) -> None:
        index = InvertedIndex()
        index.add(1, "old")
        index.delete(1)
        index.add(1, "new")

        self.assertEqual(index.search("old"), [])
        self.assertEqual(index.search("new"), [1])

    def test_search_and_skips_deleted_docs(self) -> None:
        index = InvertedIndex()
        index.add(1, "a b")
        index.add(2, "a b")
        index.add(3, "a")
        index.delete(1)

        self.assertEqual(index.search_and("a", "b"), [2])

    def test_tokenization(self) -> None:
        index = InvertedIndex()
        index.add(10, "A+b_c--D 123")

        self.assertEqual(index.search("a"), [10])
        self.assertEqual(index.search("b"), [10])
        self.assertEqual(index.search("c"), [10])
        self.assertEqual(index.search("d"), [10])
        self.assertEqual(index.search("123"), [10])


if __name__ == "__main__":
    unittest.main()
