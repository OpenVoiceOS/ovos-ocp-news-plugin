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
| `docs/` | User pages. `docs/check_examples.py` compares some of their facts with the source |

## Setup

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow . pytest
```

## Test and lint

```bash
.venv/bin/pytest test -v                              # build-tests.yml; calls the real sources
.venv/bin/pytest test/unittests/test_tsf_gr1.py -v    # recorded answers, no network
ruff check . --exclude _gh_automations                # lint.yml
python3 docs/check_examples.py                        # docs against the source; no workflow runs it
```

- `build-tests.yml` builds a wheel, installs it and runs `pytest test` on each Python version that it lists.
- `coverage.yml` runs `pytest test/` with coverage of `ovos_ocp_news_plugin`.
- `lint.yml` reports ruff findings. A ruff finding does not fail the job.
- `opm-check.yml` requires that ovos-plugin-manager finds the entry point `ovos-ocp-news-plugin`.

## Rules that a test enforces

- `test_sei_plugins.py` sends each URL in `URL_MAPPINGS` to the stream handler, with and without `news//`, and requires a `uri`. The handler returns the input address when a source fails, so this test does not detect a failed source.
- `tsf()` returns a result whose `uri` ends with `/mp3/audio.mp3`, and `None` for a page with no audio link.
- `gr1()` returns a result whose `uri` is the final address of the Rai relay. When that request has no status 200, the `uri` is the relay address.

## Docs

Change `docs/providers.md` when you change `URL_MAPPINGS`, a result title or a source address.
Change the number of prefixes in `README.md` and `docs/index.md` too.
`docs/check_examples.py` does not compare the return values, the failure table or the Georgia Today result keys. Read the source when you change them.
