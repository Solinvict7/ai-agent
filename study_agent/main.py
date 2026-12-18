from study_agent.books import create_client
from study_agent.cli import run_cli


def main() -> None:
    with create_client() as client:
        run_cli(client)


if __name__ == "__main__":
    main()
