import unittest

from main import LinkedList, fib, find_min


class IntroPracticeTests(unittest.TestCase):
    def test_find_min_returns_smallest_value(self):
        self.assertEqual(find_min([2, 2, 4, 1]), 1)

    def test_find_min_returns_none_for_empty_list(self):
        self.assertIsNone(find_min([]))

    def test_fib_returns_expected_values(self):
        self.assertEqual(fib(0), 0)
        self.assertEqual(fib(1), 1)
        self.assertEqual(fib(7), 13)

    def test_fib_returns_none_for_negative_number(self):
        self.assertIsNone(fib(-1))

    def test_linked_list_counts_and_finds_values(self):
        linked_list = LinkedList()
        linked_list.append(1)
        linked_list.append(2)
        linked_list.append(3)

        self.assertEqual(linked_list.count(), 3)
        self.assertTrue(linked_list.find(2))
        self.assertFalse(linked_list.find(4))


if __name__ == "__main__":
    unittest.main()
