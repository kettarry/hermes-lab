# Hermes Lab

![Hermes Lab](docs/media/banner.svg)

[![CI](https://img.shields.io/github/actions/workflow/status/kettarry/hermes-lab/ci.yml?branch=main&label=CI&style=flat)](https://github.com/kettarry/hermes-lab/actions/workflows/ci.yml?query=branch%3Amain)
[![License](https://img.shields.io/github/license/kettarry/hermes-lab?style=flat)](LICENSE)

**English** · [Русский](README.ru.md) | [Guide (RU)](https://kettarry.github.io/hermes-lab/) · [Setup (RU)](https://kettarry.github.io/hermes-lab/reproduce.html) · [Troubleshooting (RU)](https://kettarry.github.io/hermes-lab/troubleshooting.html)

Send a ComfyUI workflow from a MacBook to a Windows PC with an RTX 4080. The Mac gets a PNG back. The model weights stay on the PC.

Nord and Grom, two Hermes agents, can also exchange messages over a separate A2A channel. Rendering does not require Hermes. Messaging does not require a GPU.

[![The Mac and Windows host, with separate paths for rendering and agent messages](docs/assets/diagrams/topology.svg)](https://kettarry.github.io/hermes-lab/)

## Choose a first test

| Goal | Start here | Expected result |
| --- | --- | --- |
| Render on the PC | [GPU lab](docs/lab.html) | A PNG on the Mac |
| Connect two agents | [Hermes pair](docs/hermes.html) | A reply from the other agent |

Review [SSH permissions](docs/link.html) before you start. Follow the [setup guide](docs/reproduce.html) for your test. For offline use, download the repository and open `docs/index.html`. The detailed guides and diagrams are in Russian.

## What we verified

Two requests from the Mac produced two 1024 × 1024 PNGs. Nord received a reply from Grom and transferred a file to Grom’s storage with a SHA-256 check. In a separate local Windows test, Nord’s inbound bridge replied through DeepSeek. We also verified bridge startup at sign-in. [Test results and limits](https://kettarry.github.io/hermes-lab/index.html#что-удалось-проверить)

## Build the guide

Use Python 3.11 or later and GNU Make.

```sh
python -m pip install -r requirements.txt
make ci
```

To rebuild only the HTML, run `python src/build.py`. Edit the [overview](src/content/index.md) and other pages in `src/content/`. Styles, JavaScript and SVG diagrams live in `docs/assets/`.

This repository contains a guide, not an installer. Keep `.env` files, keys, live profiles, model weights and logs out of Git. The [license](LICENSE) covers the guide. Models and software have their own terms.

[Examples](examples/README.md) · [Design decisions](docs/decisions.html) · [Kanban workflow](docs/workflow.html)