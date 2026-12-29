import sys


def main():
    # Build your GPT-2 inference engine in pure Python (stdlib only)!
    # Stage 1: parse a .safetensors header and print tensor names -> {dtype, shape} as JSON.
    #
    # Usage: python -m app.main <command> ...
    if len(sys.argv) < 2:
        print("Usage: python -m app.main <command> ...", file=sys.stderr)
        sys.exit(1)

    raise NotImplementedError("Stage 1 is not implemented yet — read the stage instructions!")


if __name__ == "__main__":
    main()
