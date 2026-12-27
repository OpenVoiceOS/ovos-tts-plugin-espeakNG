# Languages, voices and SSML

<!-- agent-hint
covers: language and voice selection, the espeak-ng command, voice configs, SSML tags, limits
source: ovos_tts_plugin_espeakng/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: python.md, ../README.md
-->

This page tells how the plugin selects a language and a voice. It also lists the SSML tags and the limits.

## The command

Without speech options, the plugin runs this command for each text that it synthesizes. The text can hold more than one sentence.

```text
espeak-ng -m -w <wav_file> -v <lang>+<voice> <text>
```

The plugin inserts configured speech options before the text. For example, the README configuration adds `-a 80 -p 20 -s 135`. The `-m` flag stays in place for SSML.

A call can give `lang` and `voice`. When a call gives none, the plugin uses its configuration. The [README](../README.md#configuration) lists the keys and the defaults.

## Languages

The plugin holds no language list of its own. It passes the language to espeak-ng, so your espeak-ng build decides which languages speak. To print the languages of your build, run:

```bash
espeak-ng --voices
```

`available_languages` comes from the same output. The plugin builds it with these rules:

- It skips a code of three characters.
- It cuts a longer dialect code to its first part. A code is longer when it has more than two parts, or a part that is not two characters.
- A longer code that starts with `en-us` or `en-gb` becomes `en-us` or `en-gb`.

The list does not limit the languages that a call can give.

## Voices

`voice` is the name of an espeak-ng voice variant. The default is `m1`.

The entry point `ovos-tts-plugin-espeakng.config`, in the group `opm.tts.config`, publishes voice configurations for tools that read them through ovos-plugin-manager. The list is grouped by language. Each espeak voice that the plugin keeps gives these two configurations.

| `voice` | `gender` | Display name |
| :--- | :--- | :--- |
| `m1` | `male` | the espeak voice name, then "Male" |
| `f1` | `female` | the espeak voice name, then "Female" |

Each configuration has the priority 90 and is marked as offline. The plugin builds the list when Python imports it. Without `espeak-ng` or `espeak` on `PATH`, the list is empty.

## SSML

The `-m` flag tells espeak-ng to read SSML markup. The plugin declares these tags:

`speak`, `say-as`, `voice`, `audio`, `prosody`, `break`, `emphasis`, `sub`, `tts:style`, `p`, `s`, `mark`

ovos-plugin-manager filters the tags before synthesis when you speak through OpenVoiceOS or ovos-tts-server. It keeps a tag when the tag text contains one of the declared names. The names `p` and `s` are short, so most tags pass.

The plugin changes a tag that holds `%` and a `+` or `-` sign. It removes the sign and the `%`, and divides the whole number by 100. For example, `rate+50%` becomes `rate0.5`.

## Limits

- The sign of a percentage is lost. `+50%` and `-50%` both become `0.5`.
- A tag that holds `%` and also a hyphen in another place can raise `ValueError`. An example is `pitch="x-low"` with a `rate` in percent in the same tag.
- The plugin does not check the language when it loads.
- The plugin does not read the exit status of espeak-ng. When espeak-ng fails, `get_tts` still returns the path, and the file can be missing.
- `available_languages` and the voice configurations ignore the `binary` key. They use the program on `PATH`.

---
[Home](index.md) · [Next →](python.md)
