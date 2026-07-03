import bisect
import re


class InvertedIndex:
    def __init__(self) -> None:
        self._postings: dict[str, list[int]] = {}
        self._doc_terms: dict[int, set[str]] = {}
        self._deleted: set[int] = set()

    def add(self, doc_id: int, text: str) -> None:
        terms = set(self._tokenize(text))

        if doc_id in self._doc_terms:
            self._remove_doc_from_postings(doc_id, self._doc_terms[doc_id])

        self._doc_terms[doc_id] = terms
        self._deleted.discard(doc_id)

        for term in terms:
            posting = self._postings.setdefault(term, [])
            index = bisect.bisect_left(posting, doc_id)
            if index == len(posting) or posting[index] != doc_id:
                posting.insert(index, doc_id)

    def search(self, term: str) -> list[int]:
        normalized = term.lower()
        return [
            doc_id
            for doc_id in self._postings.get(normalized, [])
            if doc_id not in self._deleted
        ]

    def search_and(self, term1: str, term2: str) -> list[int]:
        left = self._postings.get(term1.lower(), [])
        right = self._postings.get(term2.lower(), [])
        result: list[int] = []
        i = 0
        j = 0

        while i < len(left) and j < len(right):
            left_doc = left[i]
            right_doc = right[j]

            if left_doc == right_doc:
                if left_doc not in self._deleted:
                    result.append(left_doc)
                i += 1
                j += 1
            elif left_doc < right_doc:
                i += 1
            else:
                j += 1

        return result

    def delete(self, doc_id: int) -> None:
        if doc_id in self._doc_terms:
            self._deleted.add(doc_id)

    def _remove_doc_from_postings(self, doc_id: int, terms: set[str]) -> None:
        for term in terms:
            posting = self._postings.get(term)
            if not posting:
                continue

            index = bisect.bisect_left(posting, doc_id)
            if index < len(posting) and posting[index] == doc_id:
                posting.pop(index)

            if not posting:
                del self._postings[term]

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return [
            token.lower()
            for token in re.split(r"[^a-zA-Z0-9]+", text)
            if token
        ]


if __name__ == "__main__":
    index = InvertedIndex()
    index.add(1, "Hello, World!")
    index.add(2, "hello hello world python")

    print(index.search("hello"))
    print(index.search_and("hello", "python"))

    index.delete(1)
    print(index.search("hello"))
