import argparse


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="python -m src.index", description="Build the LanceDB index.")
    p.add_argument("--rebuild", action="store_true", help="Drop and rebuild the chunks table.")
    p.add_argument("--dry-run", action="store_true", help="Parse and chunk only; skip embedding and writes.")
    return p


def main() -> None:
    build_arg_parser().parse_args()
    raise NotImplementedError("Week 2: run unified ingestion pipeline")


if __name__ == "__main__":
    main()
