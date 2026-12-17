import argparse
import json

from app.config import get_settings
from app.service import RAGService


def main():
    parser = argparse.ArgumentParser(description="Local RAG lab CLI")
    commands = parser.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("ingest")
    ingest.add_argument("--path", default="data/docs")
    ask = commands.add_parser("ask")
    ask.add_argument("--question", required=True)
    ask.add_argument("--top-k", type=int, default=None)
    evaluate_cmd = commands.add_parser("evaluate")
    evaluate_cmd.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    service = RAGService(get_settings())
    if args.command == "ingest":
        print(f"Indexed chunks: {service.ingest(args.path)}")
    elif args.command == "ask":
        print(json.dumps(service.ask(args.question, args.top_k), ensure_ascii=False, indent=2))
    else:
        from app.evaluation import evaluate

        k = args.k or service.settings.top_k
        print(json.dumps(evaluate(service, k=k), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
