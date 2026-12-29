import fs from 'node:fs';
import path from 'node:path';
import { Marked } from 'marked';
import katex from 'katex';
import { createHighlighter, type Highlighter } from 'shiki';
import { COURSES_DIR, listCourseSlugs, listReferenceFiles, parseFrontmatter, readCourse } from './course-fs.mjs';

export interface ExtensionMeta {
  slug: string;
  title: string;
  description: string;
}

export interface ResourceLink {
  title: string;
  url: string;
}

export interface StageCheck {
  question: string;
  options: string[];
  answer: number;
  explanation: string;
}

export interface StageMeta {
  order: number;
  id: string;
  title: string;
  difficulty: 'very_easy' | 'easy' | 'medium' | 'hard';
  extension: string;
  estimate: number;
  concepts: string[];
  conceptSlugs: { label: string; slug: string }[];
  test: string;
  hints: string[];
  hintsHtml: string[];
  bodyHtml: string;
  slug: string; // e.g. "01-bind-to-a-port"
  check?: StageCheck;
  ref_files: string[];
}

export interface CourseMeta {
  slug: string;
  title: string;
  short_name: string;
  tagline: string;
  difficulty: 'easy' | 'medium' | 'hard';
  status: 'live' | 'beta' | 'alpha' | 'early_access' | 'deprecated';
  category: 'networking' | 'systems' | 'databases' | 'languages' | 'ai' | 'security';
  estimated_hours: number;
  order: number;
  description: string;
  descriptionHtml: string;
  skills: string[];
  prerequisites: string[];
  program: string;
  programHtml: string;
  real_world: string;
  realWorldHtml: string;
  extensions: ExtensionMeta[];
  resources: ResourceLink[];
  stages: StageMeta[];
  baseStageCount: number;
  extensionStageCount: number;
  refFiles: string[];
}

export interface ConceptEntry {
  slug: string;
  label: string;
  count: number;
  courses: string[];
  items: {
    courseSlug: string;
    courseShort: string;
    stageOrder: number;
    stageSlug: string;
    stageId: string;
    stageTitle: string;
    difficulty: string;
  }[];
}

export interface LearningPath {
  slug: string;
  title: string;
  tagline: string;
  audience: string;
  courses: { slug: string; why: string }[];
}

export interface CourseLabLink {
  label: string;
  href: string;
  description: string;
}

export const COURSE_LABS: Record<string, CourseLabLink> = {
  'http-server': {
    label: 'HTTP & RESP Wire Frame Builder',
    href: '/labs#wire-frame',
    description: 'Inspect CRLF boundaries, Content-Length, and raw hex bytes interactively.',
  },
  redis: {
    label: 'RESP Wire Frame Builder',
    href: '/labs#wire-frame',
    description: 'Encode Redis commands into RESP arrays and bulk strings byte by byte.',
  },
  'dns-server': {
    label: 'DNS 12-Byte Header Bit Explorer',
    href: '/labs#dns-header',
    description: 'Toggle QR, OPCODE, RD, RA, and RCODE flags and inspect the packed hex bytes.',
  },
  sqlite: {
    label: 'SQLite Varint Encoder / Decoder',
    href: '/labs#sqlite-varint',
    description: 'Visualize 7-bit big-endian continuation bits for SQLite integers and payload sizes.',
  },
  tokenizer: {
    label: 'BPE Tokenizer Merge Stepper',
    href: '/labs#bpe-tokenizer',
    description: 'Step through UTF-8 byte counts, top pair selection, and token merges live.',
  },
  'inference-engine': {
    label: 'BPE Tokenizer Merge Stepper',
    href: '/labs#bpe-tokenizer',
    description: 'See how raw text becomes token IDs before entering the embedding matrix.',
  },
  'rag-engine': {
    label: 'RAG Hybrid Search & RRF Simulator',
    href: '/labs#rag-rrf',
    description: 'Compare BM25, TF-IDF cosine, naive score sums, and Reciprocal Rank Fusion live.',
  },
  'rate-limiter': {
    label: 'Rate Limiter Burst Playground',
    href: '/labs#rate-limiter-lab',
    description: 'Watch fixed windows, sliding counters, and token buckets handle boundary spikes.',
  },
  'lsm-tree': {
    label: 'LSM-Tree & Bloom Filter Lab',
    href: '/labs#lsm-bloom',
    description: 'PUT/DELETE keys, flush SSTables, watch Bloom skips, and compact tombstones live.',
  },
  git: {
    label: 'Git Object Header & SHA-1 Hasher',
    href: '/labs#git-object',
    description: 'Inspect exact `<type> <len>\\0<body>` bytes and compute the real SHA-1 path.',
  },
  'mcp-server': {
    label: 'MCP JSON-RPC Stdio Trace Stepper',
    href: '/labs#mcp-trace',
    description: 'Step through initialize, silent notifications, tool calls, and prompt templates.',
  },
};

export const LEARNING_PATHS: LearningPath[] = [
  {
    slug: 'networking',
    title: 'Networking & Wire Protocols',
    tagline: 'Go from raw TCP bytes to binary DNS packets, peer-to-peer BitTorrent swarms, and packet filtering.',
    audience: 'Best starting path for web and backend engineers who want to demystify sockets and RFCs.',
    courses: [
      { slug: 'http-server', why: 'Warm up with TCP sockets, text parsing, threading, and gzip.' },
      { slug: 'rate-limiter', why: 'Protect APIs with windows, token/leaky buckets, HTTP 429, and weighted costs.' },
      { slug: 'dns-server', why: 'Level up to UDP datagrams, bitfields, and DNS name compression.' },
      { slug: 'bittorrent', why: 'Combine HTTP trackers, binary peer wire framing, and SHA-1 integrity.' },
      { slug: 'firewall', why: 'Apply protocol knowledge to packet inspection and rule enforcement.' },
    ],
  },
  {
    slug: 'systems-storage',
    title: 'Storage, Systems & Distributed',
    tagline: 'Understand processes, immutable object graphs, B-trees, append-only logs, and in-memory data stores.',
    audience: 'Ideal for developers aiming at senior backend, infra, or database internals roles.',
    courses: [
      { slug: 'shell', why: 'Master stdin/stdout, processes, pipelines, quoting, and signals.' },
      { slug: 'git', why: 'Build content-addressed storage, SHA-1 trees, and commit DAGs.' },
      { slug: 'sqlite', why: 'Decode real binary database pages, varints, and B-tree scans.' },
      { slug: 'lsm-tree', why: 'Build a write-optimized storage engine with WAL, SSTables, Bloom filters, and compaction.' },
      { slug: 'kafka', why: 'Implement binary broker framing, correlation IDs, and log topics.' },
      { slug: 'redis', why: 'Scale a full RESP server with expiry, RDB/AOF, streams, and replication.' },
      { slug: 'docker', why: 'Legacy deep dive into container isolation concepts.' },
    ],
  },
  {
    slug: 'languages',
    title: 'Languages, Compilers & Text',
    tagline: 'Progress from regex matching engines to a full Lox tree-walk interpreter with closures and classes.',
    audience: 'Built for learners who want sharp recursive thinking and parser/AST intuition.',
    courses: [
      { slug: 'grep', why: 'Practice pattern matching, character classes, anchors, and backtracking.' },
      { slug: 'interpreter', why: 'Build a complete scanner, parser, resolver, and evaluator from scratch.' },
    ],
  },
  {
    slug: 'ai-stack',
    title: 'AI & Agent Engineering',
    tagline: 'Build the entire modern AI stack from byte-pair tokens to inference, tool protocols, and coding agents.',
    audience: 'For engineers who use LLMs daily and want to understand every layer below the API.',
    courses: [
      { slug: 'tokenizer', why: 'Turn UTF-8 text into BPE token streams matching GPT-2 rules.' },
      { slug: 'inference-engine', why: 'Implement transformer forward passes and token generation loops.' },
      { slug: 'rag-engine', why: 'Build chunking, BM25, TF-IDF vectors, RRF fusion, reranking, semantic caching, and evals.' },
      { slug: 'mcp-server', why: 'Expose typed tools and resources over the Model Context Protocol.' },
      { slug: 'claude-code', why: 'Wire tool calling, agent loops, skills, and diagnostics end to end.' },
    ],
  },
];

export const CATEGORY_LABELS: Record<CourseMeta['category'], string> = {
  networking: 'Networking',
  systems: 'Systems & CLI',
  databases: 'Databases',
  languages: 'Languages & Text',
  ai: 'AI & Agents',
  security: 'Security',
};

export const DIFFICULTY_LABELS: Record<string, string> = {
  very_easy: 'Very easy',
  easy: 'Easy',
  medium: 'Medium',
  hard: 'Hard',
};

export const STATUS_LABELS: Record<CourseMeta['status'], string> = {
  live: 'Stable',
  beta: 'Beta',
  alpha: 'Alpha',
  early_access: 'Early access',
  deprecated: 'Legacy',
};

const SUPPORTED_LANGS = [
  'python',
  'bash',
  'sh',
  'shell',
  'json',
  'yaml',
  'sql',
  'toml',
  'ini',
  'diff',
  'http',
  'markdown',
  'javascript',
  'typescript',
  'powershell',
  'c',
  'text',
] as const;

const LANG_ALIASES: Record<string, string> = {
  py: 'python',
  python3: 'python',
  console: 'bash',
  zsh: 'bash',
  shellsession: 'bash',
  yml: 'yaml',
  js: 'javascript',
  ts: 'typescript',
  ps1: 'powershell',
  pwsh: 'powershell',
  txt: 'text',
  plaintext: 'text',
  resp: 'text',
  lox: 'javascript',
  dns: 'text',
  hex: 'text',
  wire: 'text',
  binary: 'text',
  ebnf: 'text',
  regex: 'text',
  conf: 'ini',
};

const highlighter: Highlighter = await createHighlighter({
  themes: ['github-dark-default'],
  langs: [...SUPPORTED_LANGS],
});

function resolveLang(raw?: string): string {
  if (!raw) return 'text';
  const clean = raw.trim().toLowerCase().split(/\s+/)[0];
  const mapped = LANG_ALIASES[clean] ?? clean;
  return (SUPPORTED_LANGS as readonly string[]).includes(mapped) ? mapped : 'text';
}

function escapeHtml(str: string): string {
  return str
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

export function highlightCode(code: string, lang?: string): string {
  const resolved = resolveLang(lang);
  if (resolved === 'text') {
    return `<pre class="shiki-fallback"><code>${escapeHtml(code)}</code></pre>`;
  }
  try {
    return highlighter.codeToHtml(code, {
      lang: resolved,
      theme: 'github-dark-default',
    });
  } catch {
    return `<pre class="shiki-fallback"><code>${escapeHtml(code)}</code></pre>`;
  }
}

function renderKatex(expr: string, displayMode: boolean): string {
  try {
    return katex.renderToString(expr.trim(), {
      displayMode,
      throwOnError: false,
      strict: 'ignore',
      output: 'htmlAndMathml',
    });
  } catch {
    return escapeHtml(expr);
  }
}

const blockMathExtension = {
  name: 'blockMath',
  level: 'block' as const,
  start(src: string) {
    return src.indexOf('$$');
  },
  tokenizer(src: string) {
    const match = /^ {0,3}\$\$([\s\S]+?)\$\$[ \t]*(?:\n|$)/.exec(src);
    if (!match) return undefined;
    return {
      type: 'blockMath',
      raw: match[0],
      text: match[1].trim(),
    };
  },
  renderer(token: { text: string }) {
    return `<div class="math-block">${renderKatex(token.text, true)}</div>\n`;
  },
};

const INLINE_MATH_SIGNAL = /[\\_^={}]| < | > |\s[+\-]\s|^[a-z]$|^[A-Z]\([A-Za-z0-9^_+\- ]+\)$/;

const inlineMathExtension = {
  name: 'inlineMath',
  level: 'inline' as const,
  start(src: string) {
    const idx = src.indexOf('$');
    return idx >= 0 ? idx : undefined;
  },
  tokenizer(src: string) {
    if (!src.startsWith('$') || src.startsWith('$$')) return undefined;
    const match = /^\$([^\n$`"<>]{1,80}?)\$(?![A-Za-z0-9$])/.exec(src);
    if (!match) return undefined;
    const expr = match[1];
    if (expr.startsWith(' ') || expr.endsWith(' ')) return undefined;
    if (!INLINE_MATH_SIGNAL.test(expr)) return undefined;
    return {
      type: 'inlineMath',
      raw: match[0],
      text: expr,
    };
  },
  renderer(token: { text: string }) {
    return `<span class="math-inline">${renderKatex(token.text, false)}</span>`;
  },
};

const inlineBlockMathExtension = {
  name: 'inlineBlockMath',
  level: 'inline' as const,
  start(src: string) {
    return src.indexOf('$$');
  },
  tokenizer(src: string) {
    const match = /^\$\$([\s\S]+?)\$\$/.exec(src);
    if (!match) return undefined;
    return {
      type: 'inlineBlockMath',
      raw: match[0],
      text: match[1].trim(),
    };
  },
  renderer(token: { text: string }) {
    return `<div class="math-block">${renderKatex(token.text, true)}</div>`;
  },
};

const mdRenderer = new Marked({
  gfm: true,
  breaks: false,
  extensions: [blockMathExtension, inlineBlockMathExtension, inlineMathExtension],
  renderer: {
    code({ text, lang }) {
      const label = (lang || '').trim().split(/\s+/)[0];
      const badge = label && label !== 'text' ? `<span class="code-lang">${escapeHtml(label)}</span>` : '';
      return `<div class="code-wrap">${badge}${highlightCode(text, lang)}</div>`;
    },
  },
});

export function renderMd(md: string): string {
  if (!md) return '';
  return mdRenderer.parse(md) as string;
}

export function slugifyConcept(name: string): string {
  return name
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

let cache: CourseMeta[] | null = null;
let conceptCache: ConceptEntry[] | null = null;

export function getAllCourses(): CourseMeta[] {
  if (cache && import.meta.env.PROD) return cache;
  const slugs = listCourseSlugs();
  const courses: CourseMeta[] = slugs.map((slug) => {
    const raw = readCourse(slug);
    const refFiles = listReferenceFiles(slug).map((f) => f.path);
    const stagesDir = path.join(COURSES_DIR, slug, 'stages');
    const stages: StageMeta[] = fs.existsSync(stagesDir)
      ? fs
          .readdirSync(stagesDir)
          .filter((f) => f.endsWith('.md'))
          .map((f) => {
            const { data, body } = parseFrontmatter(fs.readFileSync(path.join(stagesDir, f), 'utf8'));
            const hints: string[] = Array.isArray(data.hints) ? data.hints.map(String) : [];
            const concepts: string[] = Array.isArray(data.concepts) ? data.concepts.map(String) : [];
            const order = Number(data.order ?? 0);
            const id = String(data.id ?? order);
            const rawCheck = data.check;
            const check: StageCheck | undefined =
              rawCheck &&
              typeof rawCheck === 'object' &&
              typeof rawCheck.question === 'string' &&
              Array.isArray(rawCheck.options) &&
              rawCheck.options.length >= 2 &&
              typeof rawCheck.answer === 'number'
                ? {
                    question: String(rawCheck.question),
                    options: rawCheck.options.map(String),
                    answer: Number(rawCheck.answer),
                    explanation: String(rawCheck.explanation ?? ''),
                  }
                : undefined;

            return {
              order,
              id,
              title: String(data.title ?? f),
              difficulty: (data.difficulty ?? 'easy') as StageMeta['difficulty'],
              extension: String(data.extension ?? 'base'),
              estimate: Number(data.estimate ?? 25),
              concepts,
              conceptSlugs: concepts
                .map((label) => ({ label, slug: slugifyConcept(label) }))
                .filter((c) => c.slug.length > 0),
              test: String(data.test ?? ''),
              hints,
              hintsHtml: hints.map((h) => renderMd(h)),
              bodyHtml: renderMd(body),
              slug: `${String(order).padStart(2, '0')}-${id}`,
              check,
              ref_files: Array.isArray(data.ref_files) ? data.ref_files.map(String) : [],
            };
          })
          .sort((a, b) => a.order - b.order)
      : [];

    const baseStageCount = stages.filter((s) => s.extension === 'base').length;
    const extensionStageCount = stages.length - baseStageCount;

    return {
      slug,
      title: String(raw.title ?? slug),
      short_name: String(raw.short_name ?? raw.title ?? slug),
      tagline: String(raw.tagline ?? '').trim(),
      difficulty: (raw.difficulty ?? 'medium') as CourseMeta['difficulty'],
      status: (raw.status ?? 'live') as CourseMeta['status'],
      category: (raw.category ?? 'systems') as CourseMeta['category'],
      estimated_hours: Number(raw.estimated_hours ?? Math.max(4, Math.round(stages.length * 0.5))),
      order: Number(raw.order ?? 99),
      description: String(raw.description ?? '').trim(),
      descriptionHtml: renderMd(String(raw.description ?? '')),
      skills: Array.isArray(raw.skills) ? raw.skills.map(String) : [],
      prerequisites: Array.isArray(raw.prerequisites) ? raw.prerequisites.map(String) : [],
      program: String(raw.program ?? '').trim(),
      programHtml: renderMd(String(raw.program ?? '')),
      real_world: String(raw.real_world ?? '').trim(),
      realWorldHtml: renderMd(String(raw.real_world ?? '')),
      extensions: Array.isArray(raw.extensions)
        ? raw.extensions.map((e: any) => ({
            slug: String(e.slug),
            title: String(e.title ?? e.slug),
            description: String(e.description ?? '').trim(),
          }))
        : [],
      resources: Array.isArray(raw.resources)
        ? raw.resources.map((r: any) => ({
            title: String(r.title),
            url: String(r.url),
          }))
        : [],
      stages,
      baseStageCount,
      extensionStageCount,
      refFiles,
    };
  });

  courses.sort((a, b) => a.order - b.order || a.title.localeCompare(b.title));
  cache = courses;
  return courses;
}

export function getCourse(slug: string): CourseMeta | undefined {
  return getAllCourses().find((c) => c.slug === slug);
}

export function getAllConcepts(): ConceptEntry[] {
  if (conceptCache && import.meta.env.PROD) return conceptCache;
  const map = new Map<string, ConceptEntry>();
  for (const course of getAllCourses()) {
    for (const stage of course.stages) {
      for (const { label, slug } of stage.conceptSlugs) {
        let entry = map.get(slug);
        if (!entry) {
          entry = { slug, label, count: 0, courses: [], items: [] };
          map.set(slug, entry);
        }
        entry.count++;
        if (!entry.courses.includes(course.slug)) entry.courses.push(course.slug);
        entry.items.push({
          courseSlug: course.slug,
          courseShort: course.short_name,
          stageOrder: stage.order,
          stageSlug: stage.slug,
          stageId: stage.id,
          stageTitle: stage.title,
          difficulty: stage.difficulty,
        });
      }
    }
  }
  const entries = Array.from(map.values()).sort((a, b) => b.count - a.count || a.label.localeCompare(b.label));
  conceptCache = entries;
  return entries;
}
