![Resort Pricing Simulation](docs/banner.svg)

# Resort Pricing Simulation

**Python · NumPy · pandas · Monte Carlo simulation**

Should a 280-room resort charge $280 or $360 a night in peak season? This model simulates 100,000 days at each rate and compares profit, risk and overbooking.

**Answer under the stated assumptions:** $360 earns about **$17,500 more per day**, and stays ahead unless demand at that price is roughly **25% weaker** than assumed.

![Simulated daily profit at each room rate](reports/figures/profit_distributions.png)

## Results

| Per day | $280 | $360 |
| --- | --- | --- |
| Mean profit | $59,969 | $77,484 |
| Standard deviation | $3,273 | $6,112 |
| 5th percentile profit | $54,729 | $65,072 |
| Chance the resort sells out | 89.5% | 3.6% |
| Chance of turning guests away | 88.2% | 3.3% |
| Mean compensation paid | $5,225 | $86 |

- The advantage of $360 is $17,515 per day (95% simulation interval: $17,467 to $17,564). That interval covers random draws only. It does not cover wrong assumptions.
- **Overbooking does nothing at $360.** Demand at that rate never exceeds 280, so the overbooking limit is never reached. My first write-up recommended "$360 with 5% overbooking"; the 5% part has no effect.
- **At $280, overbooking loses money.** Mean profit falls from $63,634 with no overbooking to $54,142 at 15%, because compensation costs more than the filled rooms earn.

![Extra profit at $360 as demand weakens](reports/figures/demand_sensitivity.png)

## What I did

Individual project. I set the assumptions, chose a distribution for each uncertain input, built the original model as a linked Excel workbook with 1,000 trials per rate, and wrote the recommendation.

For this repository the model was rebuilt in Python and checked against the workbook. The workbook means were $60,210 and $77,171, within sampling error of the figures above. The demand sensitivity, overbooking comparison and automated tests were added at this stage. The rebuild and documentation were AI-assisted.

## Skills shown

| Skill | Where to see it |
| --- | --- |
| Turning a business decision into a testable model | [`src/model.py`](src/model.py), [assumptions](docs/methodology.md) |
| Choosing distributions and justifying them | [`docs/methodology.md`](docs/methodology.md) |
| Risk analysis beyond the average | [`rate_comparison.csv`](reports/rate_comparison.csv) |
| Stress-testing a recommendation | [`sensitivity_demand.csv`](reports/sensitivity_demand.csv), [`sensitivity_overbooking.csv`](reports/sensitivity_overbooking.csv) |
| Verification with hand-worked days | [`tests/test_model.py`](tests/test_model.py) |

## Data

There is no real dataset. The resort is fictional and every input is a scenario assumption, listed in [`docs/methodology.md`](docs/methodology.md).

## Method

Each simulated day draws online reservations from a price-specific table, walk-ins and miscellaneous costs from normal distributions, and late cancellations from a binomial distribution. Fixed rules then work out who gets a room, who is compensated, and the day's profit. Both rates use the same random seed, which makes the comparison sharper.

## Validation

- Two days worked by hand, one under capacity and one over it, must match to the dollar.
- Occupied rooms can never exceed 280, and a day with no demand can only lose its fixed costs.
- Results are compared with the original workbook.

## Limitations

- The demand curves drive the answer, and they are assumptions rather than booking records. Test them before using a result like this.
- The model pays $400 compensation to walk-ins who are turned away, as the original did. Real resorts would normally compensate booked guests only. Under that rule the gap narrows to about $12,400, and $360 still wins.
- Inputs are independent. In reality, a storm could raise cancellations and cut walk-ins together.
- One room type, one night, peak season only. Fixed overheads and lost goodwill are excluded.

## Run it

```bash
git clone https://github.com/Yusuf047/resort-pricing-simulation.git
cd resort-pricing-simulation
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python run_simulation.py          # about 2 seconds
python make_figures.py
```

Tested on Python 3.13. No API keys are needed. To run the checks:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m ruff check .
```

## Files

| Path | Purpose |
| --- | --- |
| `src/model.py` | Assumptions, daily profit rules, simulation, break-even search |
| `run_simulation.py` | Rate comparison and sensitivity runs |
| `reports/` | Saved results and figures |
| `docs/methodology.md` | Every assumption and why it was chosen |

## Licence

The code is released under the [MIT licence](LICENSE).

This is a postgraduate coursework project, not a production pricing tool.
