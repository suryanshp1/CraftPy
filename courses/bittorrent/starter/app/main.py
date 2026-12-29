import json
import sys


def main():
    # You can use print statements for debugging — send them to stderr so stdout
    # stays clean for commands like `decode`, `info`, and `peers`.
    print("Logs from your program will appear here!", file=sys.stderr)

    # Stage 1: decode bencoded strings when invoked as `python -m app.main decode 5:hello`.
    # Uncomment the code below, run `python tester.py` and read the stage instructions.
    #
    # command = sys.argv[1]
    # if command == "decode":
    #     bencoded_value = sys.argv[2].encode()
    #     colon_index = bencoded_value.index(b":")
    #     length = int(bencoded_value[:colon_index])
    #     decoded = bencoded_value[colon_index + 1 : colon_index + 1 + length]
    #     print(json.dumps(decoded.decode()))
    # else:
    #     raise NotImplementedError(f"Unknown command {command}")


if __name__ == "__main__":
    main()
