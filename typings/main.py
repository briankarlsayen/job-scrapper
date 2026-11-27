from typing import TypedDict, Literal

class EnvConfig(TypedDict):
    env: Literal["dev", "prod"]
    show_logs: bool
    limit_jobs: bool
    job_limit: int
    send_logs: bool
    show_browser: bool

TriggerConfig = Literal["manual", "cron", "reboot"]