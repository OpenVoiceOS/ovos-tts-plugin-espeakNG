# HTTP server and Docker

<!-- agent-hint
covers: ovos-tts-server with this plugin, the container image, the compose file
source: Dockerfile, docker-compose.yml, .github/workflows/docker.yml
generated: no
verify: python3 docs/check_examples.py
see: python.md, ../README.md
-->

This page tells how to serve the plugin over HTTP with [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server), with or without a container.

## Run the container

```bash
docker run --rm -p 9666:9666 ghcr.io/openvoiceos/ovos-tts-plugin-espeakng:dev
```

Then ask for speech. Give the language in the request:

```bash
curl 'http://localhost:9666/synthesize/hello%20world?lang=en-us' --output hello.wav
```

The server passes the `lang` and `voice` query values to the plugin. To read the status of the server, request `http://localhost:9666/status`.

The workflow `docker.yml` publishes the `dev` tag from the `dev` branch.

## Build the image

In a clone of the repository, run:

```bash
docker build -t ovos-tts-plugin-espeakng .
docker run --rm -p 9666:9666 ovos-tts-plugin-espeakng
```

The image holds espeak-ng, the plugin from your clone and ovos-tts-server. It runs the server on port `9666` with `--cache`, which saves the audio to disk. The configuration in the image sets the voice `m1`.

## Compose file

`docker-compose.yml` starts the service `espeakng-tts` on port `9666` and checks `/status` every 60 seconds. The file names the `latest` tag of the image. Change that tag to `dev`, which the workflow publishes. Then run:

```bash
docker compose up
```

## Run without a container

Install the espeak-ng program first, as the [README](../README.md#install) tells. Then run:

```bash
uv pip install --prerelease=allow ovos-tts-plugin-espeakng ovos-tts-server
ovos-tts-server --engine ovos-tts-plugin-espeakng
```

The server listens on `0.0.0.0`, port `9666`, so other machines on your network can reach it. Use `--host 127.0.0.1` to accept only local requests.

---
[← Prev](python.md) · [Home](index.md)
