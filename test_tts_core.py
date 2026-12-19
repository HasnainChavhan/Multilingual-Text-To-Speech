import unittest
from tts_core import collect_audio, validate

async def chunks(*items):
    for item in items:
        yield item

class ValidationTests(unittest.TestCase):
    def test_supported_voice(self):
        self.assertEqual(validate(" नमस्कार ", "Marathi", "Female"), ("नमस्कार", "mr-IN-AarohiNeural"))
    def test_empty(self):
        with self.assertRaises(ValueError):
            validate("  ", "Hindi", "Male")
    def test_unknown(self):
        with self.assertRaises(ValueError):
            validate("hello", "Unknown", "Male")
    def test_limit(self):
        with self.assertRaises(ValueError):
            validate("a"*2001, "Hindi", "Male")

class CollectionTests(unittest.IsolatedAsyncioTestCase):
    async def test_audio(self):
        self.assertEqual(await collect_audio(chunks({"type":"metadata"},{"type":"audio","data":b"A"},{"type":"audio","data":b"B"})),b"AB")
    async def test_empty(self):
        with self.assertRaises(RuntimeError):
            await collect_audio(chunks({"type":"metadata"}))
    async def test_bounded(self):
        with self.assertRaises(ValueError):
            await collect_audio(chunks({"type":"audio","data":b"123"}),max_bytes=2)

if __name__ == "__main__":
    unittest.main()
