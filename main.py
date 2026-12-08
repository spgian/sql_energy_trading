"""
CSV Inputs and Hourly Cash Flows.

Prices are inputs, not market-clearing results. All metered generation is
sold at the node. Positive VPPA cash flow means money received by that party.

"""
import csv
from pathlib import Path

# 1. inputs
project_id = "WIND_01"
generation_node_id = "NODE_WIND_01"
settlement_hub_id = "HUB_A"
strike_price_usd_per_mwh = 60.0
data_file = Path(__file__).resolve().parent / "data" / "hourly_market_inputs.csv"
contract_share = 1.0
#100% of the wind farm's metered electricity generation is covered by the VPPA.
#This 100% coverage applies to every delivery hour during the contract term.

# 2. Start the counters and totals at zero.
hour_count = 0
total_generation_mwh = 0.0
total_physical_revenue_usd = 0.0
total_vppa_generator_cashflow_usd = 0.0
total_vppa_buyer_cashflow_usd = 0.0
total_combined_generator_revenue_usd = 0.0

# 3. Report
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

# 4. Read the CSV and apply the same calculations to each delivery hour.
with data_file.open("r", newline="", encoding="utf-8-sig") as csv_file:
    reader = csv.DictReader(csv_file)

    for row in reader:
        delivery_start_utc = row["delivery_start_utc"]
        energy_component_usd_per_mwh = float(row["energy_component_usd_per_mwh"])
        congestion_component_usd_per_mwh = float(
            row["congestion_component_usd_per_mwh"]
        )
        marginal_loss_component_usd_per_mwh = float(
            row["marginal_loss_component_usd_per_mwh"]
        )
        hub_price_usd_per_mwh = float(row["hub_price_usd_per_mwh"])
        generation_mwh = float(row["generation_mwh"])

        node_price_usd_per_mwh = (
            energy_component_usd_per_mwh
            + congestion_component_usd_per_mwh
            + marginal_loss_component_usd_per_mwh
        )
        basis_usd_per_mwh = node_price_usd_per_mwh - hub_price_usd_per_mwh

        # Generation is already MWh, so no duration multiplier is needed.
        physical_revenue_usd = generation_mwh * node_price_usd_per_mwh
        contracted_generation_mwh = generation_mwh * contract_share
        vppa_generator_cashflow_usd = contracted_generation_mwh * (
            strike_price_usd_per_mwh - hub_price_usd_per_mwh
        )
        vppa_buyer_cashflow_usd = -vppa_generator_cashflow_usd
        combined_generator_revenue_usd = (
            physical_revenue_usd + vppa_generator_cashflow_usd
        )

        hour_count += 1
        total_generation_mwh += generation_mwh
        total_physical_revenue_usd += physical_revenue_usd
        total_vppa_generator_cashflow_usd += vppa_generator_cashflow_usd
        total_vppa_buyer_cashflow_usd += vppa_buyer_cashflow_usd
        total_combined_generator_revenue_usd += combined_generator_revenue_usd

        print(
            f"{delivery_start_utc:<25} {generation_mwh:>6.2f} "
            f"{node_price_usd_per_mwh:>8.2f} {basis_usd_per_mwh:>8.2f} "
            f"{physical_revenue_usd:>10.2f} {vppa_generator_cashflow_usd:>+11.2f} "
            f"{combined_generator_revenue_usd:>11.2f}"
        )

# 5. Print the totals after every row has been processed.
if hour_count == 0:
    raise ValueError("The CSV contains no hourly observations.")

print()
print(f"Hours processed: {hour_count}")
print(f"Total generation: {total_generation_mwh:.2f} MWh")
print(f"Total physical revenue: {total_physical_revenue_usd:.2f} USD")
print(f"Total generator VPPA cash flow: {total_vppa_generator_cashflow_usd:+.2f} USD")
print(f"Total buyer VPPA cash flow: {total_vppa_buyer_cashflow_usd:+.2f} USD")
print(f"Total combined generator revenue: {total_combined_generator_revenue_usd:.2f} USD")