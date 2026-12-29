import argparse


def main():
    # You can use print statements for debugging — they show up in the tester output.
    print("Logs from your program will appear here!")

    parser = argparse.ArgumentParser(description="Build your own Firewall (WAF)")
    parser.add_argument("--listen", type=int, default=8080, help="Port to listen on")
    parser.add_argument("--upstream", default="http://127.0.0.1:9000", help="Upstream URL")
    parser.add_argument("--rules", default=None, help="Path to rules JSON file")
    parser.add_argument("--log", default=None, help="Path to JSONL audit log file")
    parser.add_argument("--threshold", type=int, default=5, help="Anomaly score block threshold")
    parser.add_argument("--mode", choices=("enforce", "monitor"), default="enforce")
    _args = parser.parse_args()

    # Stage 1: start an HTTP server on ("127.0.0.1", _args.listen) that responds
    # 200 OK with JSON {"status": "ok"} to GET /__health.
    # Run `python tester.py` and follow the stage instructions.


if __name__ == "__main__":
    main()
