#!/usr/bin/env node
/**
 * Pedagogical & quality audit gate across all courses in courses/.
 * Usage:
 *   node scripts/audit-courses.mjs
 *   node scripts/audit-courses.mjs --strict   # exit 1 if any quality threshold fails
 */
import fs from 'node:fs';
import path from 'node:path';
import { COURSES_DIR, listCourseSlugs, parseFrontmatter } from '../src/lib/course-fs.mjs';

const strict = process.argv.includes('--strict');
const slugs = listCourseSlugs().sort();

const issues = [];
let totalStages = 0;
let totalBase = 0;
let baseWithCheck = 0;
let totalChecks = 0;
let totalDiagrams = 0;
let totalDupLines = 0;
let missingTesterCmd = 0;

const IGNORED_REPEATED = [
  /^Run this stage's automated test directly, then verify all prior stages still pass:$/i,
  /^In terminal 2, run this stage's test suite/i,
  /^Save a small `\.lox` snippet to `example\.lox`, then run:$/i,
  /^Verify this stage in isolation \(and with regressions\):$/i,
  /^And run this stage's test suite:$/i,
  /^Start your server:$/i,
  /^Run your server in terminal 1:$/i,
];

const rows = [];

for (const slug of slugs) {
  const stagesDir = path.join(COURSES_DIR, slug, 'stages');
  if (!fs.existsSync(stagesDir)) continue;
  const files = fs.readdirSync(stagesDir).filter((f) => f.endsWith('.md')).sort();
  const n = Math.max(1, files.length);

  let base = 0;
  let baseChk = 0;
  let chk = 0;
  let diag = 0;
  let words = 0;
  let noTester = 0;
  const lineFreq = new Map();

  for (const file of files) {
    const raw = fs.readFileSync(path.join(stagesDir, file), 'utf8');
    const { data, body } = parseFrontmatter(raw);
    const isBase = (data.extension ?? 'base') === 'base';

    totalStages++;
    if (isBase) {
      base++;
      totalBase++;
    }
    if (data.check && typeof data.check.question === 'string' && Array.isArray(data.check.options)) {
      chk++;
      totalChecks++;
      if (isBase) {
        baseChk++;
        baseWithCheck++;
      }
    }
    if (/[┌─│└├┤┬┴┼→←↑↓▶▼]|\+---/.test(body)) {
      diag++;
      totalDiagrams++;
    }
    words += body.trim().split(/\s+/).filter(Boolean).length;

    const hasTester = /python\s+tester\.py/.test(body);
    if (!hasTester) {
      noTester++;
      missingTesterCmd++;
      issues.push(`${slug}/${file}: missing \`python tester.py\` command`);
    }

    const seenInFile = new Set();
    for (const rawLine of body.split('\n')) {
      const line = rawLine.trim();
      if (line.length < 60) continue;
      if (line.startsWith('`') || line.startsWith('|') || line.startsWith('#') || line.startsWith('>')) continue;
      if (/^python(\d)?\s/.test(line) || /^curl\s/.test(line)) continue;
      if (IGNORED_REPEATED.some((re) => re.test(line))) continue;
      if (!seenInFile.has(line)) {
        seenInFile.add(line);
        lineFreq.set(line, (lineFreq.get(line) ?? 0) + 1);
      }
    }
  }

  const dupThreshold = Math.max(4, Math.ceil(files.length * 0.3));
  const dups = [...lineFreq.entries()].filter(([, c]) => c >= dupThreshold);
  totalDupLines += dups.length;
  for (const [line, count] of dups) {
    issues.push(`${slug}: repeated boilerplate (${count}/${files.length} stages): "${line.slice(0, 75)}..."`);
  }
  if (baseChk < base) {
    issues.push(`${slug}: ${base - baseChk}/${base} base stages missing \`check\` quiz`);
  }

  rows.push({
    slug,
    stages: files.length,
    base,
    baseChk,
    chk,
    avgW: Math.round(words / n),
    diagPct: Math.round((diag / n) * 100),
    dups: dups.length,
    noTester,
  });
}

const pad = (v, w, right = false) => (right ? String(v).padStart(w) : String(v).padEnd(w));
console.log(
  [
    pad('COURSE', 17),
    pad('STG', 3, true),
    pad('BASE_CHK', 8, true),
    pad('ALL_CHK', 7, true),
    pad('AVG_W', 5, true),
    pad('DIAG%', 5, true),
    pad('DUPS', 4, true),
    pad('NO_TST', 6, true),
  ].join(' ')
);
console.log('-'.repeat(63));
for (const r of rows) {
  console.log(
    [
      pad(r.slug, 17),
      pad(r.stages, 3, true),
      pad(`${r.baseChk}/${r.base}`, 8, true),
      pad(`${r.chk}/${r.stages}`, 7, true),
      pad(r.avgW, 5, true),
      pad(`${r.diagPct}%`, 5, true),
      pad(r.dups, 4, true),
      pad(r.noTester, 6, true),
    ].join(' ')
  );
}
console.log('-'.repeat(63));
console.log(
  `Totals: ${slugs.length} courses | ${totalStages} stages | base checks ${baseWithCheck}/${totalBase} (${Math.round(
    (baseWithCheck / Math.max(1, totalBase)) * 100
  )}%) | total checks ${totalChecks} | diagrams ${totalDiagrams} | dup boilerplate lines ${totalDupLines} | missing tester cmd ${missingTesterCmd}`
);

if (issues.length > 0) {
  console.log(`\nFindings (${issues.length}):`);
  for (const iss of issues) console.log(`  - ${iss}`);
  if (strict) process.exit(1);
} else {
  console.log('\nAll quality gates passed.');
}
