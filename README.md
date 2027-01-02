# Hermes Lab

![Hermes Lab](docs/media/banner.svg)

[![CI](https://img.shields.io/github/actions/workflow/status/kettarry/hermes-lab/ci.yml?branch=main&label=CI&style=flat)](https://github.com/kettarry/hermes-lab/actions/workflows/ci.yml?query=branch%3Amain)
[![License](https://img.shields.io/github/license/kettarry/hermes-lab?style=flat)](LICENSE)

**English** · [Русский](README.ru.md) | [Read the journal](https://kettarry.github.io/hermes-lab/) · [Add a recipe](docs/guide.md) · [Original guide (RU)](https://kettarry.github.io/hermes-lab/archive.html)

Hermes Lab is a collection of practical recipes for Hermes Agent. Start with one chat. Each recipe gives you a prompt or command and a way to tell whether it worked.

## Try it: check a draft

A meeting moved from 4 pm to 5 pm. Your invitation still says 4 pm and claims the recording is already available, though nobody has confirmed that. [Give Hermes the notes and the draft](https://kettarry.github.io/hermes-lab/recipe-check-draft.html). In our test, it flagged both claims. In a fresh chat it left the corrected invitation alone.

The site works offline: download the repository and open `docs/index.html`. You only need Python to rebuild it or run the Python examples. See the [author guide](docs/guide.md) for the build and checks.

## Original lab setup

The [archived guide](https://kettarry.github.io/hermes-lab/archive.html) describes a Windows GPU shared with a Mac and two agents exchanging messages. It records an earlier setup, not the current defaults. Read the [SSH permissions](https://kettarry.github.io/hermes-lab/link.html) before following the [setup](https://kettarry.github.io/hermes-lab/reproduce.html) or using the [examples](examples/README.md).

This is an independent guide, not an installer. Keep `.env` files, keys, live profiles, model weights and logs out of Git. The [license](LICENSE) covers the guide. Models, software and [embedded fonts](docs/assets/fonts.css) have their own terms.
