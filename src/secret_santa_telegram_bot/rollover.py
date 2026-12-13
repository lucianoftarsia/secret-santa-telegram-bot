import argparse

from .storage import RESTRICTIONS_FILE, RESULTS_FILE, promote_results


def main() -> None:
    parser = argparse.ArgumentParser(
        description=f"Renombra {RESULTS_FILE} a {RESTRICTIONS_FILE} y reemplaza las restricciones anteriores.",
    )
    parser.parse_args()

    try:
        promote_results()
    except (OSError, ValueError) as error:
        parser.exit(1, f"No se pudieron actualizar las restricciones. {error}\n")

    print(f"{RESULTS_FILE} pasó a ser {RESTRICTIONS_FILE}.")


if __name__ == "__main__":
    main()
