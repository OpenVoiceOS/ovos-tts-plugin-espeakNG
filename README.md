# ovos-tts-plugin-espeakng

<!-- agent-hint
covers: what the plugin does, install, configuration keys, one Python example
source: ovos_tts_plugin_espeakng/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) text-to-speech plugin speaks with [espeak-ng](https://github.com/espeak-ng/espeak-ng). It runs the `espeak-ng` program on your device and writes a WAV file. It needs no network and no API key.

## Install

Install the espeak-ng program. On Debian or Ubuntu, run this command with root rights:

```bash
apt-get install espeak-ng
```

Install the plugin in the environment that runs OpenVoiceOS:

```bash
uv pip install --prerelease=allow ovos-tts-plugin-espeakng
```

The `--prerelease=allow` flag is necessary because the stable release 0.0.2 does not register the name `ovos-tts-plugin-espeakng` and has no `binary` key. Restart OpenVoiceOS after the install.

## Configuration

Select the plugin in `mycroft.conf`:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-espeakng",
    "ovos-tts-plugin-espeakng": {
      "speed": 135,
      "amplitude": 80,
      "pitch": 20
    }
  }
}
```

Put the keys of the plugin in a `tts.ovos-tts-plugin-espeakng` section. The five speech options accept integers or numeric strings. Omit an option to use the program’s default.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `lang` | `en-us` | The language for a call that gives no language. |
| `voice` | `m1` | The espeak-ng voice variant, for example `f1`. |
| `binary` | `espeak-ng`, else `espeak` | The path of the program. By default, the plugin searches `PATH`. |
| `amplitude` | `100` | Volume from 0 to 200 (`-a`). |
| `gap` | `0` | Pause between words in units of 10 ms at the default speed (`-g`). |
| `capital` | `0` | Mark capitals with a sound (1), the word “capitals” (2) or a pitch increase (higher values) (`-k`). |
| `pitch` | `50` | Pitch from 0 to 99 (`-p`). |
| `speed` | `175` | Approximate words per minute (`-s`). |

When OpenVoiceOS loads the plugin and this section has no `lang`, ovos-plugin-manager copies the `lang` of your configuration into it. For each spoken message, ovos-plugin-manager reads the language of the session, and that language wins over `lang`.

## Example

The plugin works from Python without a running OpenVoiceOS:

```python
from ovos_tts_plugin_espeakng import EspeakNGTTS

tts = EspeakNGTTS(config={"lang": "en-us", "voice": "f1"})
result = tts.get_tts("Hello world", "hello.wav")
print(result)  # ('hello.wav', None)
```

The second item of the result is the phoneme data. This plugin gives none.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Languages, voices and SSML](docs/voices.md) | How the plugin selects a language and a voice, the SSML tags, and the limits |
| [Use from Python](docs/python.md) | The constructor, the methods and the errors |
| [HTTP server and Docker](docs/server.md) | How to serve the plugin with ovos-tts-server |
| [TTS plugins in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/tts-plugins/) | How OpenVoiceOS selects and uses a TTS plugin |

## Credits

[espeak-ng](https://github.com/espeak-ng/espeak-ng) is the speech synthesizer that this plugin runs.

## License

The license of the plugin is GPL-3.0-or-later. See [LICENSE](LICENSE).
