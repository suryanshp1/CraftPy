import sys


def main():
    if len(sys.argv) < 3:
        print("Usage: python -m app.main <database_path> <command>", file=sys.stderr)
        sys.exit(1)

    database_file_path = sys.argv[1]
    command = sys.argv[2]

    if command == ".dbinfo":
        # You can use print statements to stderr for debugging — they won't pollute stdout.
        print("Logs from your program will appear here!", file=sys.stderr)

        # Stage 1: read the 2-byte big-endian page size at byte offset 16.
        # Uncomment the code below, run `python tester.py` and read the stage instructions.
        #
        # with open(database_file_path, "rb") as database_file:
        #     database_file.seek(16)
        #     page_size = int.from_bytes(database_file.read(2), byteorder="big")
        # print(f"database page size: {page_size}")
        raise NotImplementedError("Stage 1 is not implemented yet")
    else:
        raise NotImplementedError(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
