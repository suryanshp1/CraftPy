import sys


def main():
    # You can use print statements for debugging — they show up in the tester output.
    print("Logs from your program will appear here!", file=sys.stderr)

    # Stage 1: initialize a .git directory when run with `init`.
    # Uncomment the code below, run `python tester.py` and read the stage instructions.
    #
    # import os
    # command = sys.argv[1]
    # if command == "init":
    #     os.mkdir(".git")
    #     os.mkdir(".git/objects")
    #     os.mkdir(".git/refs")
    #     with open(".git/HEAD", "w") as f:
    #         f.write("ref: refs/heads/main\n")
    #     print("Initialized git directory")
    # else:
    #     raise RuntimeError(f"Unknown command #{command}")


if __name__ == "__main__":
    main()
