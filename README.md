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

Add the card from the card picker, or in YAML:

```yaml
type: custom:popcorn-meter-card
entity: sensor.my_percentage
```

| Option | Required | Default | Description |
|---|---|---|---|
| `entity` | yes | | Sensor or number with a value from 0 to 100 |
| `title` | no | `Popcorn Meter` | Card title |
| `removal_entity` | no | | Second value shown under the bucket |
| `secondary_label` | no | `Also` | Label for the second value |

## Example: Impeach-o-Meter

Track prediction market odds from Kalshi, refreshed once a day. Add to `configuration.yaml` and restart:

```yaml
rest:
  - resource: "https://api.elections.kalshi.com/trade-api/v2/markets?series_ticker=KXIMPEACH&status=open"
    scan_interval: 86400
    sensor:
      - name: "Impeachment odds"
        unique_id: popcorn_impeachment_odds
        unit_of_measurement: "%"
        value_template: >
          {% set m = value_json.markets | sort(attribute='close_time') | last %}
          {{ (m.last_price_dollars | float * 100) | round(0) }}
  - resource: "https://api.elections.kalshi.com/trade-api/v2/markets?series_ticker=KXTRUMPREMOVE&status=open"
    scan_interval: 86400
    sensor:
      - name: "Removal odds"
        unique_id: popcorn_removal_odds
        unit_of_measurement: "%"
        value_template: >
          {% set m = value_json.markets | sort(attribute='close_time') | last %}
          {{ (m.last_price_dollars | float * 100) | round(0) }}
```

Then the card:

```yaml
type: custom:popcorn-meter-card
entity: sensor.impeachment_odds
title: Impeach-o-Meter
removal_entity: sensor.removal_odds
secondary_label: Impeached AND removed
```

Market odds are not predictions of fact. This project is not affiliated with Kalshi.

## License

[MIT](LICENSE)
