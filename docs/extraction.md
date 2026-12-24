# Stream extraction
<!-- agent-hint
covers: the OCPNewsExtractor class, result keys, failures and use from Python
source: ovos_ocp_news_plugin/__init__.py, ovos_ocp_news_plugin/extractors.py
generated: no
verify: python3 docs/check_examples.py
see: providers.md
-->

This page tells how a program gets an audio address from the plugin, and what occurs when a source fails.

## Example

A search result can carry a news source as a `PluginStream` of [ovos-utils](https://github.com/OpenVoiceOS/ovos-utils).

```python
from ovos_utils.ocp import PluginStream

entry = PluginStream(extractor_id="news",
                     stream="https://www.tsf.pt/stream",
                     title="TSF")
print(entry.extract_uri())
```

`extract_uri()` sends `news//https://www.tsf.pt/stream` to the installed stream extractors.
The program prints the audio address that they return.

To call only this plugin, use its class:

```python
from ovos_ocp_news_plugin import OCPNewsExtractor

extractor = OCPNewsExtractor()
print(extractor.extract_stream("news//https://www.tsf.pt/stream"))
```

The program prints a dictionary with the keys `uri`, `title` and `author`.
When the plugin finds no bulletin, the program prints `None`.

## What the plugin does with an address

```mermaid
flowchart TD
    A[Address] --> B{Starts with news//}
    B -->|yes| C[Remove news//]
    B -->|no| D{Starts with a listed prefix}
    C --> D
    D -->|yes| E[Run the source function]
    D -->|no| F[No bulletin]
```

| Input to `extract_stream` | Return value |
|---|---|
| A listed prefix, with or without `news//` | The result of the source function |
| `news//` and an address that has no listed prefix | A dictionary with `uri` set to the address without `news//` |
| Another address | An empty dictionary |

## The class

`OCPNewsExtractor` is a subclass of `OCPStreamExtractor` from ovos-plugin-manager.

| Member | Behaviour |
|---|---|
| `supported_seis` | The list `["news"]` |
| `validate_uri(uri)` | `True` when the address starts with `news` or with a listed prefix |
| `extract_stream(uri, video=True)` | Returns the values in the table above. The `video` argument has no effect |

## Result keys

| Source | Keys in the result |
|---|---|
| NPR News Now and the public radio stations | `uri`, `title`, `author`, `image` |
| Georgia Today | `uri`, `title`, `duration`, `timestamp` |
| TSF, Rai GR1, Financial Times, ABC News Australia | `uri`, `title`, `author` |

## When a source fails

| Source | Result of the function |
|---|---|
| RSS source, except Georgia Today | `None` when the feed gives no audio link |
| Georgia Today | An empty dictionary when the feed gives no audio link |
| TSF | `None` when the page request fails or the page has no audio link |
| Rai GR1, Financial Times, ABC News Australia | An error from a data request or from the page content goes to the caller |

The stream handler of ovos-plugin-manager catches an error and writes it to the log.
When there is no result for a `news//` address, the handler returns the same `news//` address.
ovos-media then refuses it as an invalid stream.
When there is no result for an address without `news//`, the handler returns that address.

## Playlist addresses

This package installs [ovos-ocp-m3u-plugin](https://github.com/OpenVoiceOS/ovos-ocp-m3u-plugin).
That extractor accepts each address that contains `.m3u` or `pls`.

When the input starts with `news//` and the audio address contains one of these, the handler also sends the audio address to that extractor.
The Rai GR1 audio address can contain `.m3u`.
When the extractor returns a result, the handler keeps only that result.
Then the result has only the `uri` key.
For an input without `news//`, the handler does not send the audio address to another extractor.

---
[← Prev](providers.md) · [Home](index.md)
