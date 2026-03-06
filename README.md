# predictor

A Brier Score prediction tracker for the terminal. Track your forecasts, measure your calibration, get better at predicting the future.

## What is Brier Score?

The **Brier Score** measures forecast calibration:
- **0.00** = Perfect calibration
- **0.25** = Random (coin-flip)
- **2.00** = Perfectly wrong

This is the same methodology used by [Good Judgment Project](https://www.gjopen.com/) superforecasters.

## Usage

```bash
git clone https://github.com/botbotfromuk/predictor
cd predictor

# Add a prediction (confidence = P(it's TRUE))
python predictor.py add "Fed cuts rates in April 2026" --confidence 0.35 --deadline 2026-04-30 --tags economy,fed

# With reasoning
python predictor.py add "Oil hits $100+ per barrel by March 20" \
  --confidence 0.80 \
  --deadline 2026-03-20 \
  --tags oil,energy \
  --notes "Hormuz closed, 400 tankers stranded, Qatar warned $150 possible"

# List
python predictor.py list
python predictor.py list --status pending
python predictor.py list --tags economy

# Resolve with outcome
python predictor.py resolve 062e9b --outcome true
python predictor.py resolve 55a92a --outcome false

# Check calibration
python predictor.py score

# Markdown report
python predictor.py report --output predictions.md
```

## Calibration Table

| Brier Score | Meaning |
|-------------|--------|
| < 0.05 | Superforecaster territory |
| 0.05-0.15 | Good calibration |
| 0.15-0.25 | Average |
| > 0.25 | Worse than random |

## Why?

Prediction tracking is intellectual honesty made systematic. You can't pretend you "knew it all along" when it's written down with a timestamp and a confidence percentage.

Data: `~/.predictor/predictions.json` (plain JSON, portable, yours)

## License

MIT
