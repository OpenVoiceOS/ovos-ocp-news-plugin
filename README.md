# OCP News Plugin
<!-- agent-hint
covers: what the plugin does, how to install it, and the addresses it accepts
source: ovos_ocp_news_plugin/__init__.py, ovos_ocp_news_plugin/extractors.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin is a stream extractor for news bulletins.
A media player gives it the address of a news source, and the plugin returns the address of the audio.
The sources are TSF, Rai GR1, the Financial Times, ABC News Australia, Georgia Today, NPR News Now and a set of US public radio stations.

## Install

```bash
uv pip install --prerelease=allow ovos-ocp-news-plugin
```

The `--prerelease=allow` flag is necessary for two reasons.
The stable release has different code for TSF and Rai GR1.
The stable release also does not accept ovos-plugin-manager 3 or later.

Install the plugin in the environment that runs your media player, then restart the player.
The plugin needs an internet connection.
The `extras` extra of [ovos-media](https://github.com/OpenVoiceOS/ovos-media) includes this plugin.

## Addresses

| Address form | Example |
|---|---|
| `news//` and then a source URL | `news//https://www.tsf.pt/stream` |
| A source URL | `https://www.npr.org/podcasts/500005/npr-news-now` |

The plugin accepts 21 URL prefixes. See [Sources](docs/providers.md).

## Configuration

The plugin has no settings, and you do not add a key to `mycroft.conf`.
ovos-plugin-manager loads it from the `opm.ocp.extractor` entry point with the name `ovos-ocp-news-plugin`.

## Example

```python
from ovos_plugin_manager.ocp import load_stream_extractors

extractors = load_stream_extractors()
meta = extractors.extract_stream("news//https://www.tsf.pt/stream")
print(meta["uri"])
```

The program prints the audio address of the latest TSF bulletin.
The address changes with the bulletin.
When the plugin finds no bulletin, the program prints the input address.
[Stream extraction](docs/extraction.md) tells more about results and failures.

## Documentation

| Page | What you get there |
|---|---|
| [Sources](docs/providers.md) | Each URL prefix, the result title and the address that the plugin reads |
| [Stream extraction](docs/extraction.md) | Result keys, failures, and use from Python |
| [OCP plugins, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/ocp-plugins/) | This plugin and the other OCP stream extractors |

## Related projects

- [ovos-media](https://github.com/OpenVoiceOS/ovos-media): a media player that calls the stream extractors.
- [ovos-ocp-rss-plugin](https://github.com/OpenVoiceOS/ovos-ocp-rss-plugin): reads the RSS feeds for many of the sources.
- [ovos-ocp-m3u-plugin](https://github.com/OpenVoiceOS/ovos-ocp-m3u-plugin): extracts streams from playlists. This package installs it.

## License

[Apache-2.0](LICENSE)
