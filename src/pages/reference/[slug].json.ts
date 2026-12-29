import type { APIRoute, GetStaticPaths } from 'astro';
import path from 'node:path';
import { getAllCourses, highlightCode } from '../../lib/catalog';
import { listReferenceFiles } from '../../lib/course-fs.mjs';

function langFromPath(filePath: string): string {
  const ext = path.extname(filePath).toLowerCase();
  const map: Record<string, string> = {
    '.py': 'python',
    '.json': 'json',
    '.yaml': 'yaml',
    '.yml': 'yaml',
    '.toml': 'toml',
    '.ini': 'ini',
    '.md': 'markdown',
    '.sh': 'bash',
    '.sql': 'sql',
    '.js': 'javascript',
    '.ts': 'typescript',
    '.c': 'c',
  };
  return map[ext] ?? 'text';
}

export const getStaticPaths: GetStaticPaths = () => {
  return getAllCourses().map((c) => ({ params: { slug: c.slug } }));
};

export const GET: APIRoute = ({ params }) => {
  const slug = params.slug!;
  const files = listReferenceFiles(slug).map((f) => ({
    path: f.path,
    content: f.content,
    html: highlightCode(f.content, langFromPath(f.path)),
    lines: f.content.split('\n').length,
  }));
  return new Response(
    JSON.stringify({ slug, files }),
    {
      headers: {
        'Content-Type': 'application/json; charset=utf-8',
      },
    }
  );
};
