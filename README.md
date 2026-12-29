# 🍿 Popcorn Meter Card

A cartoon dashboard card for Home Assistant. A popcorn bucket with a face fills up as any 0-100 sensor rises.

![Popcorn Meter Card preview](preview.png)

## Features

- Popcorn piles up with the value
- The face and caption change as things heat up
- Confetti when the value has jumped 5 points or more since the last change seen in that browser
- Optional second value under the bucket
- Visual editor, no build step, no dependencies
- Animations are turned off when your device asks for reduced motion

## Install

Requires Home Assistant 2026.11 or newer.

1. Go to **Settings > Marketplace > Add from link** (needs a GitHub connection).
2. Paste `https://github.com/moimeme81/popcorn-meter-card`.
3. Download **Popcorn Meter Card**, then reload your browser.

**Manual install:** copy `popcorn-meter-card.js` to `/config/www/`, then add `/local/popcorn-meter-card.js` as a JavaScript module under dashboard resources.

## Usage

Impeach-o-Meter, with no setup. The card fetches Kalshi market odds from your browser and caches them for a day:

```yaml
type: custom:popcorn-meter-card
```

Or show any 0-100 sensor of your own:

```yaml
type: custom:popcorn-meter-card
entity: sensor.my_percentage
title: Popcorn Meter
```

| Option | Default | Description |
|---|---|---|
| `entity` | | Sensor or number from 0 to 100. Leave out to fetch from Kalshi |
| `title` | | Card title |
| `series` | `KXIMPEACH` | Kalshi series, when there is no `entity` |
| `removal_series` | `KXTRUMPREMOVE` | Second Kalshi series |
| `removal_entity` | | Second value, when using `entity` |
| `secondary_label` | | Label for the second value |

Fetched values stay in the browser. They don't create Home Assistant sensors, history or automations.

Market odds are not predictions of fact. This project is not affiliated with Kalshi.

## License

[MIT](LICENSE)
