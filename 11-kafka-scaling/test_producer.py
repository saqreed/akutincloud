import unittest

from producer import build_message


class ProducerTests(unittest.TestCase):
    def test_build_message_preserves_text_and_timestamp(self):
        self.assertEqual(
            build_message("hello", timestamp=123.45),
            {"message": "hello", "timestamp": 123.45},
        )


if __name__ == "__main__":
    unittest.main()
