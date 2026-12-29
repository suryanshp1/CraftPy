// Filesystem helpers shared by the Astro build (starter zip endpoint) and the
// verification scripts. Pure Node — no Astro APIs here.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import YAML from 'yaml';

const here = path.dirname(fileURLToPath(import.meta.url));
export const REPO_ROOT = findRepoRoot(here);
export const COURSES_DIR = path.join(REPO_ROOT, 'courses');
export const HARNESS_DIR = path.join(REPO_ROOT, 'tooling', 'harness');

function findRepoRoot(start) {
  let dir = start;
  for (let i = 0; i < 8; i++) {
    if (fs.existsSync(path.join(dir, 'courses')) && fs.existsSync(path.join(dir, 'tooling'))) return dir;
    dir = path.dirname(dir);
  }
  return process.cwd();
}

export function listCourseSlugs() {
  if (!fs.existsSync(COURSES_DIR)) return [];
  return fs
    .readdirSync(COURSES_DIR)
    .filter((d) => fs.existsSync(path.join(COURSES_DIR, d, 'course.yaml')))
    .sort();
}

export function readCourse(slug) {
  return YAML.parse(fs.readFileSync(path.join(COURSES_DIR, slug, 'course.yaml'), 'utf8'));
}

export function parseFrontmatter(src) {
  const m = /^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/.exec(src);
  if (!m) return { data: {}, body: src };
  return { data: YAML.parse(m[1]) ?? {}, body: m[2] };
}

/** Stage metadata in order, as written into tests/stages.json. */
export function readStages(slug) {
  const dir = path.join(COURSES_DIR, slug, 'stages');
  if (!fs.existsSync(dir)) return [];
  return fs
    .readdirSync(dir)
    .filter((f) => f.endsWith('.md'))
    .map((f) => {
      const { data } = parseFrontmatter(fs.readFileSync(path.join(dir, f), 'utf8'));
      return {
        order: data.order,
        id: String(data.id),
        title: data.title,
        extension: data.extension ?? 'base',
        test: data.test,
        hints: Array.isArray(data.hints) ? data.hints.map(String) : [],
        file: f,
      };
    })
    .sort((a, b) => a.order - b.order);
}

/** Collect reference implementation files for a course (for the gated reference viewer). */
export function listReferenceFiles(slug) {
  const refAppDir = path.join(COURSES_DIR, slug, 'reference', 'app');
  if (!fs.existsSync(refAppDir)) return [];
  return walk(refAppDir)
    .filter((f) => !f.rel.endsWith('.pyc'))
    .sort((a, b) => {
      if (a.rel === 'main.py') return -1;
      if (b.rel === 'main.py') return 1;
      return a.rel.localeCompare(b.rel);
    })
    .map((f) => ({
      path: `app/${f.rel}`,
      content: fs.readFileSync(f.full, 'utf8'),
    }));
}

function walk(dir, base = dir, out = []) {
  if (!fs.existsSync(dir)) return out;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.name === '__pycache__' || entry.name === '.DS_Store' || entry.name === '.pytest_cache') continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) walk(full, base, out);
    else out.push({ rel: path.relative(base, full).split(path.sep).join('/'), full });
  }
  return out;
}

/**
 * Collect every file that goes into a learner's starter project.
 * Returns a Map<relativePath, Buffer>. Later layers override earlier ones.
 */
export function starterFiles(slug, { withReference = false } = {}) {
  const files = new Map();
  const courseDir = path.join(COURSES_DIR, slug);
  const layers = [
    [HARNESS_DIR, ''],
    [path.join(courseDir, 'starter'), ''],
    [path.join(courseDir, 'tests'), 'tests/'],
  ];
  if (withReference) layers.push([path.join(courseDir, 'reference'), '']);
  for (const [dir, prefix] of layers) {
    for (const f of walk(dir)) files.set(prefix + f.rel, fs.readFileSync(f.full));
  }
  const allStages = readStages(slug);
  const stages = allStages.map(({ file, hints, ...s }) => s);
  const hintsBundle = allStages.map((s) => ({
    order: s.order,
    id: s.id,
    title: s.title,
    hints: s.hints,
  }));
  files.set('tests/stages.json', Buffer.from(JSON.stringify(stages, null, 2) + '\n'));
  files.set('tests/hints.json', Buffer.from(JSON.stringify(hintsBundle, null, 2) + '\n'));
  if (!files.has('README.md')) {
    const course = readCourse(slug);
    const readme = `# ${course.title} (Python)

${(course.tagline || '').trim()}

## Quick start in your IDE

1. Unzip this folder and open it in your IDE (or \`cd\` into it from a terminal).
2. Create a virtual environment and install pytest:

   **macOS / Linux**
   \`\`\`bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements-dev.txt
   \`\`\`

   **Windows (PowerShell)**
   \`\`\`powershell
   python -m venv .venv
   .venv\\Scripts\\Activate.ps1
   python -m pip install -r requirements-dev.txt
   \`\`\`

3. Edit \`app/main.py\` and follow the stage instructions in the web app.
4. Run the local tester after each change:

   \`\`\`bash
   python tester.py          # run your current stage (+ earlier stages)
   python tester.py --watch  # auto-rerun whenever you save a file in app/
   python tester.py --hint   # reveal a progressive hint offline
   python tester.py --list   # see all stages and local progress
   python tester.py --all    # run every stage
   python tester.py -v       # show full pytest traceback
   \`\`\`

Progress is saved locally in \`.byo/progress.json\` (schema v2). You can import that file on the **My Progress** page in the web app to sync passed stages, timestamps, and hints used — no sign-up, no uploads.

## Stages (${stages.length})

${stages.map((s) => `- Stage ${s.order}: ${s.title}${s.extension !== 'base' ? ` (${s.extension})` : ''}`).join('\n')}
`;
    files.set('README.md', Buffer.from(readme));
  }
  return files;
}

/** Write the starter project (optionally with the reference solution) to `outDir`. */
export function assemble(slug, outDir, opts = {}) {
  fs.rmSync(outDir, { recursive: true, force: true });
  for (const [rel, buf] of starterFiles(slug, opts)) {
    const dest = path.join(outDir, rel);
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.writeFileSync(dest, buf);
  }
  return outDir;
}
