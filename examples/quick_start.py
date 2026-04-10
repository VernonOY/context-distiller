"""Quick start example for context-distiller."""

from pathlib import Path

from context_distiller import Distiller


def main() -> None:
    # Point to your knowledge base directory
    kb_path = Path("./knowledge_base")

    if not kb_path.exists():
        print(f"Create a knowledge_base directory at {kb_path.resolve()} first.")
        print("Subdirectories: api_docs/, factor_registry/, domain_rules/, research_history/")
        return

    # Initialize and ingest
    distiller = Distiller(knowledge_dir=kb_path)
    stats = distiller.ingest()
    print(f"Ingested {stats['documents']} documents → {stats['chunks']} chunks")

    # Query for context
    context = distiller.get_context(
        task="帮我实现一个量价背离因子, 用过去20日数据",
        token_budget=4000,
    )
    print("\n--- Retrieved Context ---")
    print(context or "(no results)")


if __name__ == "__main__":
    main()
