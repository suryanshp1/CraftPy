import type { APIRoute, GetStaticPaths } from 'astro';
import { zipSync } from 'fflate';
import { listCourseSlugs, starterFiles } from '../../lib/course-fs.mjs';

export const getStaticPaths: GetStaticPaths = () => {
  return listCourseSlugs().map((slug) => ({ params: { slug } }));
};

export const GET: APIRoute = ({ params }) => {
  const slug = params.slug!;
  const files = starterFiles(slug);
  const folder = `byo-${slug}-python`;
  const entries: Record<string, Uint8Array> = {};
  for (const [rel, buf] of files.entries()) {
    entries[`${folder}/${rel}`] = new Uint8Array(buf);
  }
  const zipped = zipSync(entries, { level: 6 });
  return new Response(Buffer.from(zipped), {
    headers: {
      'Content-Type': 'application/zip',
      'Content-Disposition': `attachment; filename="${folder}.zip"`,
    },
  });
};
