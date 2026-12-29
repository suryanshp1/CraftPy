import sys


def main():
    # In MCP stdio mode, stdout is strictly reserved for JSON-RPC messages.
    # Send any debug logs to stderr so you never corrupt the protocol stream:
    print("Logs from your program will appear here!", file=sys.stderr)

    # Stage 1: read newline-delimited JSON-RPC messages from sys.stdin and
    # respond to "ping" with an empty result object on sys.stdout.
    #
    # Uncomment the lines below, run `python tester.py`, and read Stage 1.
    #
    # import json
    # for line in sys.stdin:
    #     line = line.strip()
    #     if not line:
    #         continue
    #     msg = json.loads(line)
    #     if msg.get("method") == "ping":
    #         resp = {"jsonrpc": "2.0", "id": msg.get("id"), "result": {}}
    #         print(json.dumps(resp), flush=True)


if __name__ == "__main__":
    main()
