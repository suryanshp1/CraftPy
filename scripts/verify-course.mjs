#!/usr/bin/env node
// Verify a course end-to-end:
//   1. the blank starter must FAIL stage 1 (tests actually test something)
//   2. the reference solution must PASS every stage
//   3. every stage file has a matching test file and required frontmatter
//   4. optional --audit mode checks learner guide depth and catches boilerplate
//
// Usage:
//   node scripts/verify-course.mjs <slug...|--all> [--keep]
//   node scripts/verify-course.mjs --audit [--strict] [slug...]
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { assemble, listCourseSlugs, parseFrontmatter, readStages, readCourse, COURSES_DIR } from '../src/lib/course-fs.mjs';

const args = process.argv.slice(2);
const keep = args.includes('--keep');
const auditMode = args.includes('--audit');
const strict = args.includes('--strict');
const slugs = args.includes('--all') || (auditMode && args.filter((a) => !a.startsWith('--')).length === 0)
  ? listCourseSlugs()
  : args.filter((a) => !a.startsWith('--'));

if (!slugs.length) {
  console.error('usage: node scripts/verify-course.mjs <slug...|--all> [--keep] | --audit [--strict] [slug...]');
  process.exit(2);
}

const BOILERPLATE_PATTERNS = [
  /Review the wire format and requirements for/i,
  /handle this stage cleanly/i,
  /Implement the behavior cleanly in `app\/`/i,
];

function auditCourse(slug) {
  const sdir = path.join(COURSES_DIR, slug, 'stages');
  const files = fs.existsSync(sdir) ? fs.readdirSync(sdir).filter((f) => f.endsWith('.md')).sort() : [];
  let thin = 0;
  let boilerplate = 0;
  let noTryIt = 0;
  let noMistakes = 0;
  let fewHints = 0;
  let noConcepts = 0;
  let checks = 0;
  const issues = [];

  for (const f of files) {
    const raw = fs.readFileSync(path.join(sdir, f), 'utf8');
    const { data, body } = parseFrontmatter(raw);
    const words = body.split(/\s+/).filter(Boolean).length;
    const fileIssues = [];
    if (words < 140) { thin++; fileIssues.push(`thin (${words}w)`); }
    if (!/##\s*Try it yourself/i.test(body)) { noTryIt++; fileIssues.push('no Try it'); }
    if (!/##\s*Common mistakes/i.test(body)) { noMistakes++; fileIssues.push('no Mistakes'); }
    if (!Array.isArray(data.hints) || data.hints.length < 2) { fewHints++; fileIssues.push('<2 hints'); }
    if (!Array.isArray(data.concepts) || data.concepts.length === 0) { noConcepts++; fileIssues.push('no concepts'); }
    if (data.check && typeof data.check === 'object') checks++;
    for (const re of BOILERPLATE_PATTERNS) {
      if (re.test(body)) { boilerplate++; fileIssues.push('boilerplate'); break; }
    }
    if (fileIssues.length) issues.push(`  ${f}: ${fileIssues.join(', ')}`);
  }

  return { slug, stages: files.length, thin, boilerplate, noTryIt, noMistakes, fewHints, noConcepts, checks, issues };
}

if (auditMode) {
  const rows = slugs.map(auditCourse);
  console.table(rows.map(({ issues, ...r }) => r));
  const totalIssues = rows.reduce((s, r) => s + r.thin + r.boilerplate + r.noTryIt + r.noMistakes + r.fewHints + r.noConcepts, 0);
  if (totalIssues > 0) {
    console.log(`\nTotal quality warnings: ${totalIssues}`);
    if (strict) process.exit(1);
  } else {
    console.log('\nAll audited courses pass every learner-guide quality gate.');
  }
  process.exit(0);
}

const python = process.env.PYTHON || 'python3';
let failures = 0;

for (const slug of slugs) {
  console.log(`\n=== ${slug} ===`);
  const problems = [];
  const course = readCourse(slug);
  const stages = readStages(slug);
  if (!stages.length) problems.push('no stages');
  const ids = new Set();
  stages.forEach((s, i) => {
    if (s.order !== i + 1) problems.push(`stage order gap at ${s.file} (order ${s.order}, expected ${i + 1})`);
    if (ids.has(s.id)) problems.push(`duplicate id ${s.id}`);
    ids.add(s.id);
    if (!s.title) problems.push(`${s.file}: missing title`);
    if (!s.test) problems.push(`${s.file}: missing test`);
    else if (!fs.existsSync(path.join(COURSES_DIR, slug, 'tests', s.test))) problems.push(`${s.file}: test file ${s.test} not found`);
    const extOk = s.extension === 'base' || (course.extensions || []).some((e) => e.slug === s.extension);
    if (!extOk) problems.push(`${s.file}: unknown extension ${s.extension}`);
  });
  if (problems.length) {
    console.log('  structure problems:\n   - ' + problems.join('\n   - '));
    failures++;
    continue;
  }

  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), `byo-${slug}-`));
  const starterDir = assemble(slug, path.join(tmp, 'starter'));
  const r1 = spawnSync(python, ['tester.py', '1', '--only'], { cwd: starterDir, encoding: 'utf8', timeout: 120000 });
  if (r1.status === 0) {
    console.log('  ✗ blank starter unexpectedly PASSES stage 1');
    failures++;
  } else console.log('  ✓ blank starter fails stage 1 (as it should)');

  const refDir = assemble(slug, path.join(tmp, 'reference'), { withReference: true });
  if (fs.existsSync(path.join(refDir, 'requirements.txt'))) {
    console.log('  (requirements.txt present — make sure deps are installed in your Python env)');
  }
  const r2 = spawnSync(python, ['tester.py', '--all'], { cwd: refDir, encoding: 'utf8', timeout: 1800000 });
  process.stdout.write(r2.stdout.split('\n').map((l) => '  ' + l).join('\n'));
  if (r2.status !== 0) {
    console.log(`\n  ✗ reference solution fails\n${r2.stderr}`);
    failures++;
  } else console.log(`\n  ✓ reference passes all ${stages.length} stages`);
  if (!keep) fs.rmSync(tmp, { recursive: true, force: true });
  else console.log(`  kept: ${tmp}`);
}

process.exit(failures ? 1 : 0);
