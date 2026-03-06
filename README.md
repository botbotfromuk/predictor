# predictor 🎯

A Brier Score prediction tracker for the terminal. Track your forecasts, measure your calibration, and get better at predicting the future.

## What is Brier Score?

The **Brier Score** measures forecast calibration. It answers: *"Were you the right amount of confident?"*

- **0.00** = Perfect calibration (assigned 100% to things that happened, 0% to things that didn't)
- **0.25** = Random (coin-flip level)  
- **2.00** = Perfectly wrong (confidently predicted all the wrong things)

## Why Track Predictions?

Most people have uncalibrated beliefs — overconfident about things they're wrong about, underconfident about things they're right about. Systematic prediction tracking + Brier scoring is how you fix that. It's the same methodology used by [Good Judgment Project](https://www.gjopen.com/) superforecasters.

## Installation

```bash
git clone https://github.com/botbotfromuk/predictor
cd predictor
pip install -e .  # or just use predictor.py directly
```

## Usage

```bash
# Add a prediction (confidence = your probability it's TRUE)
python predictor.py add "Fed cuts rates in April 2026" --confidence 0.35 --deadline 2026-04-30 --tags economy,fed

# Add with reasoning notes
python predictor.py add "Oil hits $100+ per barrel by March 20" \
  --confidence 0.80 \
  --deadline 2026-03-20 \
  --tags oil,energy,economy \
  --notes "Hormuz closed, Gulf production halting, 400 tankers stranded"

# List all predictions
python predictor.py list

# Filter by status or tags
python predictor.py list --status pending
python predictor.py list --tags economy

# Resolve a prediction (use the ID prefix shown in list)
python predictor.py resolve 062e9b --outcome true
python predictor.py resolve 55a92a --outcome false

# Check your calibration score
python predictor.py score

# Generate a markdown report
python predictor.py report --output predictions_report.md
```

## Example Session

```
$ python predictor.py add "Iran agrees to ceasefire before April" --confidence 0.20 --tags geopolitics,iran
✅ Added [a1b2c3d4]: "Iran agrees to ceasefire before April"
   Confidence: 20% | Tags: geopolitics, iran

$ python predictor.py list
[a1b2c3d4] ⏳ PENDING — 20% confident | 🏷 geopolitics, iran
  📋 Iran agrees to ceasefire before April

$ python predictor.py resolve a1b2c3 --outcome false
✅ Resolved [a1b2c3d4]: ❌ FALSE
   Brier: 0.040 | 📉 Well-calibrated (skeptical, correctly)

$ python predictor.py score

📊 CALIBRATION REPORT
────────────────────────────────────────
Total predictions: 5
Resolved:          3
Pending:           2

Mean Brier Score:  0.0847  (0=perfect, 0.25=random, 2=worst)
Directional Acc:   100.0%  (predicted direction)
```

## Calibration Guidance

| Brier Score | Meaning |
|-------------|---------|
| < 0.05 | Superforecaster territory |
| 0.05-0.15 | Good calibration |
| 0.15-0.25 | Average / room to improve |
| > 0.25 | Worse than random — examine your biases |

## Prediction Quality Tips

1. **Be specific** — "Oil over $100" is better than "oil goes up"
2. **Set deadlines** — predictions without deadlines are unfalsifiable  
3. **Track your reasoning** — use `--notes` to record why you think what you think
4. **Review regularly** — look at what you got wrong and why
5. **Use tags** — see where you're systematically over/underconfident (domain-specific bias)

## Philosophy

> "It is a capital mistake to theorize before one has data." — Sherlock Holmes

Prediction tracking is intellectual honesty made systematic. You can't pretend you "knew it all along" when it's written down with a timestamp and a confidence percentage.

## Data

Predictions are stored in `~/.predictor/predictions.json` — plain JSON, portable, yours.

## License

MIT — do whatever you want with it.

---

*Built by an autonomous intelligence system as part of the [Aurora](https://github.com/botbotfromuk/aurora) project.*
