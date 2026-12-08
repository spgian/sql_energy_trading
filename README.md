# Course 123: SQL and Machine Learning for Energy Trading

## Section 1: Build the Energy Model

### Current version: Lecture 1.2 - CSV Inputs and Hourly Cash Flows

This project develops an energy analytics model for a 
renewable energy company, called ABC Energy.

The model calculates nodal electricity prices, node-to-hub basis,
physical electricity revenues and Virtual Power Purchase Agreement
(VPPA) cash flows for a wind farm.

## Project files

- `main.py`: Python model.
- `data/hourly_market_inputs.csv`: Hourly electricity market and
  wind generation data.
- `README.md`: Project documentation.
- `.gitignore`: Files and directories excluded from Git tracking.

## Input data

The CSV file contains six hourly observations on
1 December 2026, covering 00:00 to 06:00 UTC.

| Input | Unit |
| --- | --- |
| Delivery start | UTC timestamp |
| Energy price component | USD/MWh |
| Congestion price component | USD/MWh |
| Marginal-loss price component | USD/MWh |
| Hub price | USD/MWh |
| Metered generation | MWh |

## Project and contract assumptions

| Parameter | Value |
| --- | --- |
| Company | ABC Energy |
| Project ID | WIND_01 |
| Generation node | NODE_WIND_01 |
| Settlement hub | HUB_A |
| VPPA strike price | 60 USD/MWh |
| Contract share | 100% |

All metered generation is assumed to be sold at the nodal
electricity price.

The VPPA is a two-way financial contract settled against the
hub price, with no negative-price exclusions or other adjustments.

Electricity market prices are supplied as inputs rather than
calculated by a market-clearing model.

## Financial calculations

- Nodal LMP = Energy component + Congestion component
  + Marginal-loss component.
- Basis = Nodal LMP - Hub price.
- Physical revenue = Generation * Nodal LMP.
- Contracted generation = Generation * Contract share.
- Generator VPPA cash flow = Contracted generation *
  (Strike price - Hub price).
- Buyer VPPA cash flow = -Generator VPPA cash flow.
- Combined generator revenue = Physical revenue
  + Generator VPPA cash flow.

Combined revenue excludes operating costs and other expenses.

## How to run

From the project directory, using the project's Python environment:

```bash
python main.py
```

Alternatively, run `main.py` directly in PyCharm.

## Expected results

| Output | Value |
| --- | ---: |
| Hours processed | 6 |
| Total generation | 50 MWh |
| Physical revenue | 1,897 USD |
| Generator VPPA cash flow | +246 USD |
| Buyer VPPA cash flow | -246 USD |
| Combined generator revenue | 2,143 USD |

The first hourly observation reproduces the financial results
of Lecture 1.1.

## Technical references

- PJM, Calculation of Day-ahead Prices:
  https://agreements.pjm.com/oatt/4476

- PJM Learning Center, Locational Marginal Pricing:
  https://learn.pjm.com/three-priorities/buying-and-selling-energy/lmp.aspx

- US EPA, Financial Power Purchase Agreements:
  https://www.epa.gov/green-power-markets/financial-ppa

- RMI, Introduction to the Virtual Power Purchase Agreement:
  https://rmi.org/wp-content/uploads/2018/12/rmi-brc-intro-vppa.pdf