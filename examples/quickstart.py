"""Quickstart example for battery-dpp."""

from battery_dpp import check_carbon_footprint, validate_gtin


def main() -> None:
    gtin_res = validate_gtin("04012345678901")
    cf_res = check_carbon_footprint(category="EV", kg_co2e_per_kwh=62.5, performance_class="B")
    print(f"GTIN valid: {gtin_res.valid} | Carbon valid: {cf_res.valid}")


if __name__ == "__main__":
    main()
