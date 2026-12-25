# ovos-tts-plugin-espeakNG

An OpenVoiceOS TTS plugin that runs the `espeak-ng` program (or `espeak`) to write a WAV file.

## Map

| File | Content |
| :--- | :--- |
| `ovos_tts_plugin_espeakng/__init__.py` | The whole plugin: `EspeakNGTTS`, `EspeakNGValidator`, `_get_voices()`, `EspeakNGTTSPluginConfig` |
| `ovos_tts_plugin_espeakng/version.py` | Version, written by the release workflows |
| `pyproject.toml` | Metadata and the entry points `opm.tts` and `opm.tts.config` |
| `test/test_tts.py`, `test/test_validator.py` | Unit tests |
| `test/end2end/test_tts_intelligibility.py` | Round trip through a speech-to-text model |
| `test/license_tests.py` | License check script; its name does not match the default pytest pattern |
| `Dockerfile`, `docker-compose.yml` | ovos-tts-server image with this plugin |
| `README.md`, `docs/` | User documentation |

## Setup

The tests need the espeak-ng program on `PATH`.

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
```

## Test and lint

| Command | Workflow that runs it |
| :--- | :--- |
| `.venv/bin/pytest test --ignore=test/end2end` | `build-tests.yml` |
| `TTS_MAX_WER=0.5 .venv/bin/pytest test/end2end/test_tts_intelligibility.py` | `tts-intelligibility.yml` |
| `ruff check .` | `lint.yml`. Ruff findings do not block. An `actionlint` finding in a workflow file fails the job. |
| `python3 docs/check_examples.py` | none; run it after a change to the code, the `Dockerfile` or the pages |

Three workflow files define their own jobs: `docker.yml`, `publish_docker.yml` and `conventional-label.yml`. The other workflow files call reusable workflows of `OpenVoiceOS/gh-automations` at `@dev`.

## Rules that tests and workflows enforce

- A missing program raises `RuntimeError`, not `ImportError` (`test/test_validator.py`).
- `modify_tag()` removes `%` and writes a fraction (`test/test_tts.py`).
- `get_tts()` writes a WAV file that has frames (`test/test_tts.py`).
- The mean word error rate of the round trip is 0.5 or less (`tts-intelligibility.yml`).
- `release_workflow.yml` and `publish_stable.yml` write `version.py`. Do not edit it by hand.
- `docker.yml` builds the image on a pull request that changes `Dockerfile`, `.dockerignore`, `pyproject.toml` or the workflow.

## Behaviour to keep in mind

- Import runs `espeak-ng --voices` (`EspeakNGTTSPluginConfig`). Without the program, the result is empty.
- `validate_lang()` does nothing.
- Work on a branch from `dev`. A push to `master` starts `publish_stable.yml`, which publishes a stable release.
