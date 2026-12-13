import argparse


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Organiza un sorteo de amigo invisible por Telegram.",
    )
    parser.parse_args()
    parser.print_help()
