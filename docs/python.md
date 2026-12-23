# Use from Python

<!-- agent-hint
covers: constructing EspeakNGTTS, get_tts, available_languages, SSML filtering, errors
source: ovos_tts_plugin_espeakng/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: voices.md, server.md
-->

This page is for a program that uses the plugin directly, without OpenVoiceOS.

## Synthesize a file

```python
from ovos_tts_plugin_espeakng import EspeakNGTTS

tts = EspeakNGTTS(config={"lang": "en-us"})
tts.get_tts("Hello world", "male.wav")
tts.get_tts("Hello world", "female.wav", voice="f1")
```

`get_tts` takes these arguments:

| Argument | Default | Meaning |
| :--- | :--- | :--- |
| `sentence` | required | The text to speak. |
| `wav_file` | required | The path of the WAV file to write. |
| `lang` | `None` | The language. `None` selects the language of the engine. |
| `voice` | `None` | The voice variant. `None` selects the voice of the engine. |

It returns the tuple `(wav_file, None)`.

## Constructor

`EspeakNGTTS` accepts the configuration as the first argument or as `config=`. It also accepts `lang=`. A `lang` key in the configuration wins over `lang=`. Without both, the language is `en-us`.

## Supported languages

`EspeakNGTTS.available_languages` is a class property. It returns a set of language codes from the installed program. See [Languages](voices.md#languages) for the rules.

## SSML

`get_tts` sends the text to espeak-ng as you give it. To filter the tags as OpenVoiceOS does, call `validate_ssml` first:

```python
from ovos_tts_plugin_espeakng import EspeakNGTTS

tts = EspeakNGTTS()
text = tts.validate_ssml('<speak>Hello <break time="1s"/> world</speak>')
tts.get_tts(text, "pause.wav")
```

## Missing program

ovos-plugin-manager runs the validator when it creates the engine. With no `binary` key and no `espeak-ng` or `espeak` on `PATH`, the validator raises this error:

```text
RuntimeError: espeak-ng executable not found. please install espeak-ng
```

A direct constructor call does not run the validator. To run the same check, call `tts.validator.validate()`. The check does not test that the `binary` path exists.

---
[← Prev](voices.md) · [Home](index.md) · [Next →](server.md)
