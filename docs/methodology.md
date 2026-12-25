# Methodology

## Fixed assumptions

| Input | Value |
| --- | --- |
| Rooms | 280 |
| Overbooking limit | 5% above capacity (294 reservations) |
| Housekeeping | $45 per occupied room |
| Walk-in premium | 15% above the base rate |
| Compensation | $400 per person turned away |
| Late cancellation fee kept | $50 |

## Uncertain inputs

| Input | Distribution | Reason |
| --- | --- | --- |
| Online reservations | Table of values per rate, below | Demand depends on price, is bounded, and need not follow a textbook curve |
| Walk-ins | Normal, mean 25, sd 5, rounded, floor of 0 | Many independent arrivals around a typical level |
| Late cancellations | Binomial, 8% of confirmed bookings | Each booking either cancels or does not |
| Miscellaneous costs | Normal, mean $1,800, sd $300, floor of 0 | Sum of many small costs |

| Reservations at $280 | 240 | 280 | 310 | 340 | 360 |
| --- | --- | --- | --- | --- | --- |
| Probability | 5% | 15% | 60% | 15% | 5% |

| Reservations at $360 | 180 | 220 | 240 | 260 | 280 |
| --- | --- | --- | --- | --- | --- |
| Probability | 5% | 20% | 50% | 20% | 5% |

## Daily rules

1. Confirm reservations up to the overbooking limit.
2. Remove late cancellations.
3. Give rooms to booked guests first, then to walk-ins.
4. Everyone left without a room is compensated.
5. Profit = room revenue + cancellation fees - housekeeping - miscellaneous costs - compensation.

## Sensitivity tests

- **Demand:** the $360 demand table is scaled from 70% to 105% of its base values. A bisection search finds the break-even point.
- **Overbooking:** each rate is run at limits of 0%, 5%, 10% and 15%.
- **Compensation rule:** the model is re-run paying booked guests only.
