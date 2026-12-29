import sys


def main():
    # You can use print statements for debugging — they show up in stderr.
    if len(sys.argv) < 3:
        print("Usage: python -m app.main <command> <filename>", file=sys.stderr)
        sys.exit(1)

    command = sys.argv[1]
    filename = sys.argv[2]

    if command != "tokenize":
        print(f"Unknown command: {command}", file=sys.stderr)
        sys.exit(1)

    with open(filename, encoding="utf-8") as f:
        source = f.read()

    # Stage 1: Scanning an empty file should print `EOF  null`.
    # Uncomment the line below and run `python tester.py`!
    # print("EOF  null")
    raise NotImplementedError("Replace this with your Lox interpreter implementation!")


if __name__ == "__main__":
    main()
