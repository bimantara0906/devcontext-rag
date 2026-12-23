import argparse


def main() -> None:
    p = argparse.ArgumentParser(description="Evaluate retrieval against the golden set.")
    p.add_argument("--golden", default="data/eval_golden.jsonl", help="Path to golden JSONL.")
    p.add_argument("--mode", choices=["dense_only", "bm25_only", "hybrid_rrf"], default="hybrid_rrf")
    p.add_argument("--top-k", type=int, default=5)
    p.parse_args()
    raise NotImplementedError("Week 3: compute Recall@5 / MRR@5 ablation table")


if __name__ == "__main__":
    main()
