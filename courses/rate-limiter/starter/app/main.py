import sys


def main() -> None:
    # You can write debug output to stderr without disturbing stdout:
    # print("debug info", file=sys.stderr)

    # Stage 1: handle `python -m app.main sim fixed-window --limit N --window W`
    # Read `<timestamp> <key>` lines from stdin and print:
    #   ALLOW <remaining_int>
    #   DENY <retry_after_2dp>

    print("Not implemented yet. Open Stage 1 and edit app/main.py!", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
