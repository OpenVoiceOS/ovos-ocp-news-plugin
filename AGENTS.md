# AGENTS.md

`ovos-ocp-news-plugin` is an OCP stream extractor. It turns the address of a news source into an audio address.

## Map

| Path | Content |
|---|---|
| `ovos_ocp_news_plugin/__init__.py` | `OCPNewsExtractor`: the `news` extractor id, address matching |
| `ovos_ocp_news_plugin/extractors.py` | One function for each source, and `URL_MAPPINGS` (URL prefix to function) |
| `ovos_ocp_news_plugin/config.py` | `OCPNewsExtractorConfig`, which no code imports and no entry point names |
| `ovos_ocp_news_plugin/version.py` | Version. The release workflow writes it: do not edit |
| `pyproject.toml` | Dependencies and the `opm.ocp.extractor` entry point |
| `test/unittests/`, `test/fixtures/` | Tests and recorded answers from TSF and Rai |
| `docs/` | User pages. `docs/check_examples.py` compares them with the source |

## Setup

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow . pytest
```

## Test and lint

```bash
.venv/bin/pytest test -v                              # build-tests.yml; needs the network
.venv/bin/pytest test/unittests/test_tsf_gr1.py -v    # recorded answers, no network
ruff check . --exclude _gh_automations                # lint.yml
python3 docs/check_examples.py                        # docs tables against the source; no workflow runs it
```

- `build-tests.yml` builds a wheel, installs it and runs `pytest test` on each Python version that it lists.
- `coverage.yml` runs `pytest test/` with coverage of `ovos_ocp_news_plugin`.
- `lint.yml` reports ruff findings. A ruff finding does not fail the job.
- `opm-check.yml` requires that ovos-plugin-manager finds the entry point `ovos-ocp-news-plugin`.

## Rules that a test enforces

- Each URL in `URL_MAPPINGS` gives a result with a `uri`, with and without `news//` (`test_sei_plugins.py`). This test calls the real sources.
- `tsf()` returns a link that ends with `/mp3/audio.mp3`, and `None` for a page with no audio link.
- `gr1()` returns the final address of the Rai relay, and the relay address when that request has no status 200.

## Docs

Change `docs/providers.md` when you change `URL_MAPPINGS`, a result title or a source address.
Change the number of prefixes in `README.md` and `docs/index.md` too.
