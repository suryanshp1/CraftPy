import sys


def main():
    # You can use print statements to stderr for debugging:
    # print("debug info", file=sys.stderr)

    # Stage 1: handle `python -m app.main bytes <text>`
    # Encode the text as UTF-8 and print its byte values separated by spaces.
    #
    # if len(sys.argv) >= 3 and sys.argv[1] == "bytes":
    #     text = sys.argv[2]
    #     print(" ".join(str(b) for b in text.encode("utf-8")))
    #     return

    print("Not implemented yet. Open Stage 1 and edit app/main.py!", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
