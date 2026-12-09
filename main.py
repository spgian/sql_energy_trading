"""
CSV Inputs and Hourly Cash Flows.

Prices are inputs, not market-clearing results. All metered generation is
sold at the node. Positive VPPA cash flow means money received by that party.

"""
from pathlib import Path

from energy_model import calculate_hour, load_market_inputs


def main():
    project_id = "WIND_01"
    generation_node_id = "NODE_WIND_01"
    settlement_hub_id = "HUB_A"
    strike_price_usd_per_mwh = 60.0
    data_file = Path(__file__).resolve().parent / "data" / "hourly_market_inputs.csv"
    contract_share = 1.0

    observations = load_market_inputs(data_file)
    results = []
    for observation in observations:
        result = calculate_hour(
            observation, strike_price_usd_per_mwh, contract_share
        )
        results.append(result)

    print(f"Project: {project_id}")
    print(f"Generation node: {generation_node_id}")
    print(f"Settlement hub: {settlement_hub_id}")
    print(f"Strike price: {strike_price_usd_per_mwh:.2f} USD/MWh")
    print(f"Contract share: {contract_share:.0%}")
    print("Prices and basis: USD/MWh. Cash flows: USD.")
    print("VPPA gen.: positive = generator receives; negative = generator pays.")
    print()
    print(
        f"{'Delivery start (UTC)':<25} {'MWh':>6} {'Node':>8} {'Basis':>8} "
        f"{'Physical':>10} {'VPPA gen.':>11} {'Combined':>11}"
    )

    for row in results:
        print(
            f"{row['delivery_start_utc'].isoformat():<25} "
            f"{row['generation_mwh']:>6.2f} "
            f"{row['node_price_usd_per_mwh']:>8.2f} "
            f"{row['basis_usd_per_mwh']:>8.2f} "
            f"{row['physical_revenue_usd']:>10.2f} "
            f"{row['vppa_generator_cashflow_usd']:>+11.2f} "
            f"{row['combined_generator_revenue_usd']:>11.2f}"
        )

    # Sum energy and cash flows across the validated observations.
    total_generation_mwh = sum(row["generation_mwh"] for row in results)
    total_physical_revenue_usd = sum(row["physical_revenue_usd"] for row in results)
    total_vppa_generator_cashflow_usd = sum(
        row["vppa_generator_cashflow_usd"] for row in results
    )
    total_vppa_buyer_cashflow_usd = sum(
        row["vppa_buyer_cashflow_usd"] for row in results
    )
    total_combined_generator_revenue_usd = sum(
        row["combined_generator_revenue_usd"] for row in results
    )

    print()
    print(f"Hours processed: {len(results)}")
    print(f"Total generation: {total_generation_mwh:.2f} MWh")
    print(f"Total physical revenue: {total_physical_revenue_usd:.2f} USD")
    print(f"Total generator VPPA cash flow: {total_vppa_generator_cashflow_usd:+.2f} USD")
    print(f"Total buyer VPPA cash flow: {total_vppa_buyer_cashflow_usd:+.2f} USD")
    print(f"Total combined generator revenue: {total_combined_generator_revenue_usd:.2f} USD")


if __name__ == "__main__":
    main()