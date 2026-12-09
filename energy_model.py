"""Reusable functions for the hourly energy model."""

import csv
from datetime import datetime, timedelta
from math import isfinite

NUMERIC_COLUMNS = (
    "energy_component_usd_per_mwh",
    "congestion_component_usd_per_mwh",
    "marginal_loss_component_usd_per_mwh",
    "hub_price_usd_per_mwh",
    "generation_mwh",
)
REQUIRED_COLUMNS = ("delivery_start_utc",) + NUMERIC_COLUMNS


def finite_number(value, field_name):
    """Convert a value to a finite number, or explain why it is invalid."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must contain a number.") from None

    if not isfinite(number):
        raise ValueError(f"{field_name} must be finite, not NaN or infinity.")

    return number


def load_market_inputs(path):
    """Read consecutive UTC hours for one project and validate the inputs."""
    observations = []

    with path.open("r", newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        headers = reader.fieldnames or []
        if (
            len(headers) != len(REQUIRED_COLUMNS)
            or set(headers) != set(REQUIRED_COLUMNS)
        ):
            raise ValueError("CSV columns must be: " + ", ".join(REQUIRED_COLUMNS))

        for raw in reader:
            try:
                if None in raw or any(value is None for value in raw.values()):
                    raise ValueError(
                        f"Each CSV row must contain {len(REQUIRED_COLUMNS)} fields."
                    )

                start = datetime.fromisoformat(raw["delivery_start_utc"])
                if start.utcoffset() != timedelta(0):
                    raise ValueError("Timestamp must be timezone-aware and in UTC.")
                if start.minute or start.second or start.microsecond:
                    raise ValueError("Delivery hours must start on the hour.")
                if observations:
                    previous = observations[-1]["delivery_start_utc"]
                    if start - previous != timedelta(hours=1):
                        raise ValueError("Hours must be consecutive, unique and ordered.")

                observation = {"delivery_start_utc": start}
                for field in NUMERIC_COLUMNS:
                    observation[field] = finite_number(raw[field], field)

                if observation["generation_mwh"] < 0:
                    raise ValueError("generation_mwh must be zero or positive.")

            except (TypeError, ValueError) as error:
                raise ValueError(f"CSV line {reader.line_num}: {error}") from None

            observations.append(observation)

    if not observations:
        raise ValueError("The CSV contains no hourly observations.")

    return observations


def calculate_hour(observation, strike_price_usd_per_mwh, contract_share):
    """Calculate one validated observation using a simple two-way VPPA."""
    strike_price_usd_per_mwh = finite_number(
        strike_price_usd_per_mwh, "strike_price_usd_per_mwh"
    )
    contract_share = finite_number(contract_share, "contract_share")
    if not 0 <= contract_share <= 1:
        raise ValueError("contract_share must be between 0 and 1.")

    generation_mwh = observation["generation_mwh"]
    hub_price_usd_per_mwh = observation["hub_price_usd_per_mwh"]
    node_price_usd_per_mwh = (
        observation["energy_component_usd_per_mwh"]
        + observation["congestion_component_usd_per_mwh"]
        + observation["marginal_loss_component_usd_per_mwh"]
    )
    basis_usd_per_mwh = node_price_usd_per_mwh - hub_price_usd_per_mwh
    physical_revenue_usd = generation_mwh * node_price_usd_per_mwh
    contracted_generation_mwh = generation_mwh * contract_share
    vppa_generator_cashflow_usd = contracted_generation_mwh * (
        strike_price_usd_per_mwh - hub_price_usd_per_mwh
    )
    vppa_buyer_cashflow_usd = -vppa_generator_cashflow_usd
    combined_generator_revenue_usd = (
        physical_revenue_usd + vppa_generator_cashflow_usd
    )

    return {
        "delivery_start_utc": observation["delivery_start_utc"],
        "generation_mwh": generation_mwh,
        "node_price_usd_per_mwh": node_price_usd_per_mwh,
        "basis_usd_per_mwh": basis_usd_per_mwh,
        "physical_revenue_usd": physical_revenue_usd,
        "contracted_generation_mwh": contracted_generation_mwh,
        "vppa_generator_cashflow_usd": vppa_generator_cashflow_usd,
        "vppa_buyer_cashflow_usd": vppa_buyer_cashflow_usd,
        "combined_generator_revenue_usd": combined_generator_revenue_usd,
    }
