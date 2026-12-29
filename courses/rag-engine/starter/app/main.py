import sys


def main():
    # Send debug logs to stderr so stdout stays clean JSON:
    # print("debug info", file=sys.stderr)

    # Stage 1: handle
    #   python -m app.main chunk <file> --doc-id <id> --size <N> --overlap <O>
    # Split the text file into overlapping character chunks and print a JSON list.

    print("Not implemented yet. Open Stage 1 and edit app/main.py!", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
