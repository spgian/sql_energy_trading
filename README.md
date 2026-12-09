# Course 123: SQL and Machine Learning for Energy Trading

## Section 1: Build the Energy Model

### Current version: Lecture 1.3 - Reusable Functions and Data Validation

This project develops an energy analytics model for a
renewable energy company, called ABC Energy.

The model calculates nodal electricity prices, node-to-hub basis,
physical electricity revenues and Virtual Power Purchase Agreement
(VPPA) cash flows for a wind farm.

The application uses reusable Python functions and validates
input data before performing the financial calculations.

## Project files

- `main.py`: Main application, contract assumptions, calculations
  workflow and financial reporting.
- `energy_model.py`: Reusable functions for loading data,
  validating inputs and calculating hourly financial results.
- `data/hourly_market_inputs.csv`: Hourly electricity market
  and wind generation data.
- `README.md`: Project documentation.
- `.gitignore`: Files and directories excluded from Git tracking,
  including automatically generated Python cache files.

## Reusable functions

| Function | Purpose |
| --- | --- |
| `finite_number()` | Converts inputs into finite floating-point numbers. |
| `load_market_inputs()` | Loads and validates hourly CSV data. |
| `calculate_hour()` | Calculates financial results for one validated delivery hour. |
| `main()` | Coordinates the application and reports the results. |

Separating data loading, validation, financial calculations
and reporting makes the application easier to maintain,
test and extend.

The reusable calculation function prepares the application
for future integration with PostgreSQL.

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

Each observation represents one hourly delivery period.

## Data validation

The application performs the following validation checks:

- All required CSV column names must be present.
- Each data row must contain the required number of fields.
- Numerical inputs must be valid numbers.
- NaN and infinite numerical values are rejected.
- Metered wind generation must be zero or positive.
- Delivery timestamps must be timezone-aware and in UTC.
- Delivery periods must start exactly on the hour.
- Delivery hours must be consecutive, unique and ordered.
- The dataset must contain at least one observation.
- The VPPA strike price must be a finite number.
- The contract share must be between 0 and 1, inclusive.

Negative electricity prices and negative financial cash flows
are permitted.

If validation fails, the application raises a `ValueError`.
For invalid CSV observations, the error message identifies
the corresponding file line using `reader.line_num`.

The complete CSV dataset is validated before the financial
calculations and reporting begin.

The validation rules reflect the assumptions of our
single-project, hourly wind generation model.

Column names specify the expected measurement units.
However, the application cannot independently verify whether
the numerical values were supplied in the correct units.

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

Generation is already measured in MWh, so no additional
delivery-duration multiplier is required.

## Application workflow

1. Define the project and contract assumptions.
2. Load the hourly CSV data.
3. Validate all input observations.
4. Calculate financial results for each delivery hour.
5. Store the hourly results.
6. Display the hourly financial report.
7. Calculate and display the total generation and cash flows.

## Python requirements

The application uses only Python's standard library.

The following standard library modules are used:

- `csv`: Reading CSV files.
- `pathlib`: Managing file paths.
- `datetime`: Processing and validating delivery timestamps.
- `math`: Checking whether numerical values are finite.

No additional Python packages are required.

## How to run

From the project directory, using the project's Python environment:

```bash
python main.py
```

Alternatively, run `main.py` directly in PyCharm.

PyCharm's debugger can also be used to inspect variables
and understand the execution of individual functions.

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

The total financial results remain unchanged from Lecture 1.2.

## Testing data validation

The validation rules can be tested by temporarily introducing
invalid inputs, such as:

- Incorrect column names.
- Extra or missing CSV fields.
- Empty numerical fields.
- Text instead of numerical values.
- NaN or infinity.
- Negative generation.
- Incorrect UTC offsets.
- Timestamps that do not start on the hour.
- Duplicate delivery hours.
- Missing delivery hours.
- Incorrectly ordered delivery hours.
- Contract shares outside the permitted range.

Restore the original valid inputs after each test.

## AI-assisted code review

AI coding assistants, such as Claude Code and Codex,
can be used to review the implementation, verify financial
calculations, identify potential errors and suggest
improvements.