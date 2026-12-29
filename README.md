# CraftPy — Build Your Own X in Python

A zero-signup, client-side Astro web app covering **19 hands-on systems engineering projects** (**490 stages**) written exclusively in **Python**, designed for building locally in **your IDE** with offline `pytest` verification.

## Features

- **No sign-up / login / backend.** All progress and personal stage notes live in browser `localStorage`, with JSON backup export/import on `/progress`.
- **19 complete Python courses (490 stages):**
  - HTTP Server (14), Git (7), grep (33), DNS Server (8), SQLite (9), Redis (124), BitTorrent (19), Kafka (25), Shell (76), Interpreter / Lox (84), Claude Code (18), Inference Engine (11), MCP Server (12), Tokenizer (8), Firewall (11), Docker (6, legacy), LSM-Tree (8), Rate Limiter (8), RAG Engine (9).
- **Downloadable IDE-ready starter ZIP per project** (`/starters/<slug>.zip`), built statically with `fflate`:
  - `app/main.py` starter skeleton
  - `tester.py` progressive local CLI test runner (`.byo/progress.json`)
  - `tests/` offline pytest suite built on Python stdlib (no external services or API keys required)
  - `.vscode/` ready-made `settings.json`, `launch.json`, and `extensions.json`
  - `README.md` tailored to each project
- **Mentor-grade stage guides:** Task, concepts, step-by-step build instructions, try-it-yourself commands, common mistakes, progressive hints (reveal one at a time), and personal scratch notes.
- **Design system:** Follows `DESIGN.md` tokens (spring mint `#00f0a0`, pale mint `#ecffe0`, ink `#000000`, canvas `#ffffff`, Titillium Web + Inter, dual pill buttons, asymmetric floating mockup cards, scrolling black marquee ticker).

## Commands

```bash
npm install      # install dependencies
npm run dev      # start local dev server (or `npx astro dev --background`)
npm run build    # build static site + all 19 starter ZIPs to dist/
```

## Verify a course's starter & reference solution

```bash
PYTHON=python3 node scripts/verify-course.mjs http-server
PYTHON=python3 node scripts/verify-course.mjs --all
```

Every course's blank starter must **fail** stage 1, and its reference implementation must **pass** every stage test.

## License & Disclaimer

CraftPy is released under the [MIT License](LICENSE). It is an independent educational project and is **not** affiliated with, endorsed by, or sponsored by any third-party product or company referenced in course titles (such as Redis, Git, SQLite, Docker, Apache Kafka, BitTorrent, or Anthropic / Claude Code). All trademarks belong to their respective owners.
