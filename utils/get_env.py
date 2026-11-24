import argparse
import json
from typings.main import EnvConfig 

def get_env() -> EnvConfig:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--env",
        choices=["dev", "prod"],
        default="dev"
    )

    args = parser.parse_args()

    with open(f"config/{args.env}.json") as f:
        config = json.load(f)

    return config
