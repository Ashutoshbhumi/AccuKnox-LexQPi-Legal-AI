import argparse, json
from .pipeline import LegalResearchPipeline
from .verification import verify_answer

def main():
    parser = argparse.ArgumentParser(prog="lexqpi")
    parser.add_argument("--db", default="data/lexqpi.sqlite3")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    ingest = commands.add_parser("ingest")
    ingest.add_argument("path")
    search = commands.add_parser("search")
    search.add_argument("query")
    search.add_argument("--top-k", type=int, default=5)
    verify = commands.add_parser("verify")
    verify.add_argument("answer")
    verify.add_argument("--passages", type=int, default=0)
    args = parser.parse_args()
    pipeline = LegalResearchPipeline(args.db)
    if args.command == "init":
        print(f"Initialized database: {args.db}")
    elif args.command == "ingest":
        print(json.dumps(pipeline.ingest(args.path), indent=2))
    elif args.command == "search":
        print(json.dumps(pipeline.search(args.query, args.top_k), indent=2))
    elif args.command == "verify":
        sample_passages = [{"chunk_id": str(i)} for i in range(args.passages)]
        print(json.dumps(verify_answer(args.answer, sample_passages).to_dict(), indent=2))
