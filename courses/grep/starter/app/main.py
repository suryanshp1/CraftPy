import sys


def match_pattern(input_line: str, pattern: str) -> bool:
    if len(pattern) == 1:
        return pattern in input_line
    raise RuntimeError(f"Unhandled pattern: {pattern}")


def main() -> None:
    if len(sys.argv) < 3 or sys.argv[1] != "-E":
        print("Expected first argument to be '-E'", file=sys.stderr)
        sys.exit(1)

    pattern = sys.argv[2]
    input_line = sys.stdin.read()

    # Send debug logs to stderr so stdout stays clean for matching lines.
    print("Logs from your program will appear here!", file=sys.stderr)

    # Stage 1: match a single literal character and exit 0 on match, 1 otherwise.
    # Uncomment the lines below and run `python tester.py`.
    #
    # if match_pattern(input_line, pattern):
    #     sys.exit(0)
    # else:
    #     sys.exit(1)
    raise NotImplementedError(f"Pattern matching not implemented yet: {pattern!r}")


if __name__ == "__main__":
    main()
