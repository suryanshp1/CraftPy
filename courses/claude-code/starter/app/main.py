import argparse
import os


def main():
    parser = argparse.ArgumentParser(description="Build your own Claude Code")
    parser.add_argument("-p", "--prompt", required=True, help="Prompt to send to the model")
    parser.add_argument("--skills-dir", help="Directory containing SKILL.md skill folders")
    parser.add_argument("--lsp-cmd", help="Command to launch an LSP server over stdio")
    args = parser.parse_args()

    # Stage 1: send args.prompt to the OpenAI-compatible /chat/completions endpoint
    # using OPENAI_BASE_URL, OPENAI_API_KEY, and MODEL, then print the assistant's reply.
    base_url = os.environ.get("OPENAI_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/")
    _ = (base_url, args)
    raise NotImplementedError("Stage 1: call /chat/completions and print the assistant reply")


if __name__ == "__main__":
    main()
