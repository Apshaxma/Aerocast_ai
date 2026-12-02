import argparse
import json
from pathlib import Path

import uvicorn

from .data import RAW, acquire, read
from .experiment import train
from .features import make_features
from .inference import Request, Service
from .registry import load


def main(argv=None):
    parser = argparse.ArgumentParser(prog="aerocast")
    parser.add_argument("--data", type=Path, default=RAW)
    parser.add_argument("--runs", type=Path, default=Path("runs"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("download").add_argument("--from-file", type=Path)
    commands.add_parser("validate")
    commands.add_parser("prepare").add_argument("--output", type=Path, required=True)
    commands.add_parser("train").add_argument(
        "--impute", choices=["median", "mean"], default="median"
    )
    commands.add_parser("evaluate")
    fc = commands.add_parser("forecast")
    fc.add_argument("--city", default="Mumbai")
    fc.add_argument("--issued")
    ui = commands.add_parser("dashboard")
    ui.add_argument("--port", type=int, default=8000)
    ui.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args(argv)
    if args.command == "download":
        print(acquire(args.from_file, args.data))
    elif args.command == "evaluate":
        print(json.dumps(load(args.runs)[1]["evaluation"], indent=2))
    elif args.command == "dashboard":
        import os

        os.environ.update(AEROCAST_DATA=str(args.data), AEROCAST_RUNS=str(args.runs))
        uvicorn.run("aerocast.api:app", host=args.host, port=args.port)
    else:
        data = read(args.data)
        if args.command == "validate":
            print(data.groupby("City").AQI.agg(["count", "size"]))
        elif args.command == "prepare":
            make_features(data).to_csv(args.output, index=False)
        elif args.command == "train":
            print(train(data, args.runs, args.impute)["id"])
        else:
            print(
                Service(data, args.runs)
                .forecast(Request(city=args.city, issued=args.issued))
                .model_dump_json(indent=2)
            )
