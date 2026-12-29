import sys


def main():
    # Send any debug logs to stderr so stdout stays clean for the tester:
    # print("debug info", file=sys.stderr)

    # Stage 1: handle:
    #   python -m app.main <db_dir> put <key> <value>
    #   python -m app.main <db_dir> get <key>
    #
    # Ensure <db_dir> exists, replay wal.log into an in-memory dict (Memtable),
    # append mutations to wal.log, print "OK" for put, and print the value or
    # "NOT_FOUND" for get.

    print("Not implemented yet. Open Stage 1 and edit app/main.py!", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
