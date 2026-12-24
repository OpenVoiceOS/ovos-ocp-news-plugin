# Sources
<!-- agent-hint
covers: each URL prefix, its source function, the result title and the address that the function reads
source: ovos_ocp_news_plugin/extractors.py
generated: no
verify: python3 docs/check_examples.py
see: extraction.md
-->

This page lists each URL prefix that the plugin accepts, and tells how the plugin finds the audio.

## How a prefix works

The plugin compares only the start of your URL with the prefix.
The rest of the URL has no effect, so each prefix gives one fixed source.
For example, each `https://www.raiplaysound.it` address gives the Rai GR1 bulletin.
The comparison is exact, and `http` is different from `https`.

A prefix is a name for a source. The plugin does not read the prefix URL itself.
The last column of the table gives the address that the plugin reads.

## Prefixes

| URL prefix | Function | Result title | The function reads |
|---|---|---|---|
| `https://www.tsf.pt/stream` | `tsf` | TSF Radio Noticias | `https://www.tsf.pt/noticiarios` |
| `https://www.raiplaysound.it` | `gr1` | Radio Giornale 1 | `https://www.raiplaysound.it/programmi/gr1.json` |
| `http://feeds.feedburner.com/gpbnews` | `gpb` | from the feed | `https://gpb-rss.streamguys1.com/gpb/georgia-today-npr-one.xml` |
| `https://www.ft.com` | `ft` | FT news briefing | `https://www.ft.com/newsbriefing` |
| `https://www.abc.net.au/news` | `abc` | ABC News Australia | `https://abcmedia.akamaized.net/news/audio/news-briefings/top-stories/` |
| `https://www.npr.org/podcasts/500005/npr-news-now` | `npr` | NPR News Now | `https://www.npr.org/rss/podcast.php?id=500005` |
| `https://www.npr.org/rss/podcast.php` | `npr` | NPR News Now | `https://www.npr.org/rss/podcast.php?id=500005` |
| `https://www.npr.org/podcasts/1100476310/aspen-public-radio-newscast` | `aspen` | Aspen Public Radio Newscast | `https://www.aspenpublicradio.org/podcast/aspen-public-radio-n/rss.xml` |
| `https://www.npr.org/podcasts/828054805/alaska-news-nightly` | `alaska_nightly` | Alaska News Nightly | `https://alaskapublic-rss.streamguys1.com/content/alaska-news-nightly-archives-alaska-public-media-npr.xml` |
| `https://www.npr.org/podcasts/381444103/k-h-n-s-f-m-local-news` | `khns` | KHNS-FM Local News | `https://www.khns.org/feed` |
| `https://www.npr.org/podcasts/1111549375/k-g-o-u-p-m-news-brief` | `kgou_pm` | KGOU PM NewsBrief | `https://www.kgou.org/podcast/kgou-pm-newsbrief/rss.xml` |
| `https://www.npr.org/podcasts/1111549080/k-g-o-u-a-m-news-brief` | `kgou_am` | KGOU AM NewsBrief | `https://www.kgou.org/podcast/kgou-am-newsbrief/rss.xml` |
| `https://www.npr.org/podcasts/1052142404/k-b-b-i-newscast` | `kbbi` | KBBI Newscast | `https://www.kbbi.org/podcast/kbbi-newscast/rss.xml` |
| `https://www.npr.org/podcasts/1090302835/first-news` | `sonoma` | First News | `https://feeds.feedblitz.com/krcbfirstnews%26x%3D1` |
| `https://www.npr.org/podcasts/1071428476/n-h-news-recap` | `nhnr` | N.H. News Recap | `https://nhpr-rss.streamguys1.com/news_recap/nh-news-recap-nprone.xml` |
| `https://www.npr.org/podcasts/1074915520/n-s-p-r-headlines` | `nspr` | NSPR Headlines | `https://www.mynspr.org/podcast/nspr-headlines/rss.xml` |
| `https://www.npr.org/podcasts/1038076755/w-s-i-u-news-updates` | `wsiu` | WSIU News Updates | `https://www.wsiu.org/podcast/wsiu-news-updates/rss.xml` |
| `https://www.npr.org/podcasts/1031233995/s-d-p-b-news` | `sdpb` | SDPB News | `https://listen.sdpb.org/podcast/sdpb-news/rss.xml` |
| `https://www.npr.org/podcasts/1033362253/the-midday-news-report` | `kvcr` | The Midday News Report | `https://www.kvcrnews.org/podcast/kvcr-midday-news-report/rss.xml` |
| `https://www.gpb.org/podcasts/georgia-today` | `georgia_today` | from the feed | `https://gpb-rss.streamguys1.com/gpb/georgia-today-npr-one.xml` |
| `https://www.gpb.org/radio/programs/georgia-today` | `georgia_today` | from the feed | `https://gpb-rss.streamguys1.com/gpb/georgia-today-npr-one.xml` |

The code holds no language tag for a source.

## RSS sources

Most functions use the RSS reader of [ovos-ocp-rss-plugin](https://github.com/OpenVoiceOS/ovos-ocp-rss-plugin).
The reader takes the first entry of the feed and the first audio link of that entry.

Each RSS function, except `georgia_today` and `gpb`, removes the query string from the audio address.
Each of these functions also adds an `image` address to the result.
`georgia_today` and `gpb` return the result of the RSS reader with no change.
The code marks the GPB news feed of the `gpb` prefix as deprecated. That prefix gives Georgia Today.

## TSF

The `tsf` function reads the TSF bulletin page and collects each link that ends with `/mp3/audio.mp3`.
A link can hold a 14-digit time stamp. The function takes the link with the latest time stamp.

## Rai GR1

The `gr1` function reads the GR1 programme list, then the data of the first card in that list.
That data holds a relay address. The function opens the relay address with a browser User-Agent.
When the answer has status 200, the result is the final address after the redirects.
In other cases, the result is the relay address.

## Financial Times

The `ft` function reads the news briefing page and finds the first `time` element.
It follows the link next to that element, and it takes the audio address from the `source` element of that page.

## ABC News Australia

The `abc` function builds the audio address from the date and hour in Sydney. Then it requests that address.
When the answer does not have status 200, the function replaces the hour with the hour number minus one.
It does not test this second address.

---
[Home](index.md) · [Next →](extraction.md)
