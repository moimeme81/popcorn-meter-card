# 🍿 Popcorn Meter

A cartoon Impeach-o-Meter for Home Assistant. A popcorn bucket with a face fills up as the odds rise.

![Popcorn Meter preview](preview.png)

One install gives you the dashboard card, a visual editor and two sensors with Kalshi market odds. No YAML needed.

## Install

Requires Home Assistant 2026.11 or newer.

1. Go to **Settings > Marketplace > Add from link** and paste `https://github.com/moimeme81/popcorn-meter-card`.
2. Download **Popcorn Meter**.
3. Restart Home Assistant.
4. Go to **Settings > Devices & services > Add integration > Popcorn Meter** and confirm.
5. Reload your browser (in the phone app: reset the frontend cache), then add the **Popcorn Meter** card to a dashboard.

**Manual install:** copy `custom_components/popcorn_meter` into `/config/custom_components/`, restart, then follow steps 4 and 5.

### Upgrading from 1.x

Version 1.x was a card only. Before installing 2.0:

- Remove the old **dashboard** download and custom repository from the Marketplace.
- Delete any hand-added `/local/popcorn-meter-card.js` dashboard resource and file.
- Remove the old `rest:` sensors from `configuration.yaml`, if you added them.

## Track anything on Kalshi

1. **Settings > Devices & services > Popcorn Meter > Add entry**.
2. Paste a market link from kalshi.com (or its ticker).
3. Pick one or more outcomes or deadlines (each becomes a sensor), and optionally name the group.
4. Add a Popcorn Meter card and choose a new sensor as **Entity**. Add one card per sensor.

The list shows each option with its current odds.

- **Questions with several outcomes** (candidates, price ranges): sorted by odds. "Front-runner (automatic)" follows whoever leads, and the card shows their name.
- **Deadline questions**: "Latest deadline (automatic)" follows the open market that closes last.

A specific market becomes unavailable once it closes.

## Default sensors

| Entity | Question | Kalshi series |
|---|---|---|
| `sensor.popcorn_impeachment_odds` | Impeached by the House? | `KXIMPEACH` |
| `sensor.popcorn_removal_odds` | Impeached and removed? | `KXTRUMPREMOVE` |

Each uses the open market with the latest deadline and its last traded price. They refresh once a day and keep history, so you can graph them or use them in automations.

## Card

It works with no options:

```yaml
type: custom:popcorn-meter-card
```

| Option | Default | Description |
|---|---|---|
| `entity` | `sensor.popcorn_impeachment_odds` | Any sensor or number from 0 to 100 |
| `title` | `Impeach-o-Meter` | Card title |
| `removal_entity` | `sensor.popcorn_removal_odds` | Second value under the bucket |
| `secondary_label` | `Impeached AND removed` | Label for the second value |

If you set your own `entity`, the other defaults no longer apply (the title becomes the sensor name).

Confetti falls when the value has jumped 5 points or more since that browser last saw it. Animations are off when your device asks for reduced motion.

## Troubleshooting

- **"Waiting for data..."**: check that the integration is added and that the sensors have a value under **Developer tools > States**.
- **"Visual editor not supported" or "Set 'entity'..."**: an old 1.x file is still loading. See *Upgrading from 1.x*.
- **Sensors unavailable**: check the Home Assistant log for `popcorn_meter`.

## Disclaimer

Market odds are not predictions of fact. This project is not affiliated with Kalshi.

## License

[MIT](LICENSE)
