import importlib
import os
import sys
import tempfile
import unittest
import wave
from unittest.mock import patch

import ovos_tts_plugin_espeakng
from ovos_tts_plugin_espeakng import EspeakNGTTS, _get_voices


class TestProsodyPercent(unittest.TestCase):
    """espeak-ng reads a signed percentage itself: +50% is 150% of the normal rate."""

    @classmethod
    def setUpClass(cls):
        cls.tts = EspeakNGTTS()

    def _seconds(self, ssml):
        path = os.path.join(tempfile.mkdtemp(), "out.wav")
        self.tts.get_tts(self.tts.validate_ssml(ssml), path)
        with wave.open(path, "rb") as f:
            return f.getnframes() / f.getframerate()

    def test_percentage_reaches_espeak_unchanged(self):
        for value in ("+50%", "-25%", "80%"):
            ssml = f'<speak><prosody rate="{value}">hello</prosody></speak>'
            self.assertEqual(self.tts.validate_ssml(ssml), ssml)

    def test_sign_selects_faster_or_slower(self):
        text = "one two three four five six seven eight nine ten"
        normal = self._seconds(f"<speak>{text}</speak>")
        faster = self._seconds(f'<speak><prosody rate="+50%">{text}</prosody></speak>')
        slower = self._seconds(f'<speak><prosody rate="-30%">{text}</prosody></speak>')
        self.assertLess(faster, normal * 0.9)
        self.assertGreater(slower, normal * 1.1)


class TestImport(unittest.TestCase):
    def test_import_without_distutils(self):
        """Python 3.12 has no distutils."""
        with patch.dict(sys.modules, {"distutils": None, "distutils.spawn": None}):
            importlib.reload(ovos_tts_plugin_espeakng)


class TestEspeakNGTTS(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tts = EspeakNGTTS()

    def test_binary_resolved(self):
        self.assertTrue(self.tts.espeak_bin)
        self.assertTrue(os.path.basename(self.tts.espeak_bin).startswith("espeak"))

    def test_voices_discovered(self):
        voices = _get_voices()
        self.assertTrue(voices, "espeak-ng reported no voices")
        # english must be available
        self.assertTrue(any(k.startswith("en") for k in voices))

    def test_available_languages(self):
        langs = self.tts.available_languages
        self.assertTrue(langs)
        self.assertTrue(any(lang.startswith("en") for lang in langs))

    def test_get_tts_speech_options(self):
        tts = EspeakNGTTS(config={"amplitude": "80", "gap": 0, "capital": 2,
                                  "pitch": 0, "speed": "135"})
        text = '<speak><prosody rate="slow">Hello</prosody></speak>'
        with patch("ovos_tts_plugin_espeakng.subprocess.call") as call:
            tts.get_tts(text, "out.wav", lang="en-gb", voice="f1")
        call.assert_called_once_with([
            tts.espeak_bin, "-m", "-w", "out.wav", "-v", "en-gb+f1",
            "-a", "80", "-g", "0", "-k", "2", "-p", "0", "-s", "135", text])

    def test_get_tts_without_speech_options(self):
        with patch("ovos_tts_plugin_espeakng.subprocess.call") as call:
            self.tts.get_tts("Hello", "out.wav")
        call.assert_called_once_with([
            self.tts.espeak_bin, "-m", "-w", "out.wav", "-v", self.tts.lang + "+" + self.tts.voice, "Hello"])

    def test_get_tts_creates_valid_wav(self):
        path = os.path.join(tempfile.mkdtemp(), "espeak_out.wav")
        wav_file, _ = self.tts.get_tts("Hello world", path)
        self.assertTrue(os.path.isfile(wav_file))
        self.assertGreater(os.path.getsize(wav_file), 0)
        with wave.open(wav_file, "rb") as f:
            self.assertGreater(f.getnframes(), 0)
            self.assertGreater(f.getframerate(), 0)


if __name__ == "__main__":
    unittest.main()
