# 🍿 Popcorn Meter Card

A cartoon dashboard card for Home Assistant. A popcorn bucket with a face fills up as any 0-100 sensor rises.

![Popcorn Meter Card preview](preview.png)

One install gives you the card, a visual editor and two sensors with Kalshi market odds, refreshed once a day. No YAML.

## Install

Requires Home Assistant 2026.11 or newer.

1. **Settings > Marketplace > Add from link**, paste `https://github.com/moimeme81/popcorn-meter-card`, and download **Popcorn Meter**.
2. Restart Home Assistant.
3. **Settings > Devices & services > Add integration > Popcorn Meter**.
4. Reload your browser or app, then add the **Popcorn Meter** card to a dashboard.

Upgrading from 1.x (the card-only version): first remove the old Dashboard download in the Marketplace, then follow the steps above.

## What you get

- `sensor.popcorn_impeachment_odds` and `sensor.popcorn_removal_odds`, with history and automations
- A card that uses them by default:

```yaml
type: custom:popcorn-meter-card
```

To show another 0-100 sensor, set `entity`. Optional: `title`, `removal_entity`, `secondary_label`.

Market odds are not predictions of fact. This project is not affiliated with Kalshi.

## License

[MIT](LICENSE)
