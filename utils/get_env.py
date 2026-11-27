import argparse, json
from typings.main import EnvConfig, TriggerConfig

def get_env() -> tuple[EnvConfig, TriggerConfig]:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--env",
        choices=["dev", "prod"],
        default="dev"
    )
    parser.add_argument(
        "--trigger",
        choices=["cron", "reload", "manual"],
        default="manual"
    )

    args = parser.parse_args()

    with open(f"config/{args.env}.json") as f:
        config = json.load(f)

    return config, args.trigger
