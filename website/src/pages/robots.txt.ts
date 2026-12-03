import { basePath, siteOrigin } from '../lib/links.mjs';

export function GET() {
  const body = [
    '# Crawlers read robots.txt only at a domain root; on a GitHub project site this file is informational.',
    'User-agent: *',
    'Allow: /',
    `Sitemap: ${siteOrigin}${basePath}/sitemap-index.xml`,
    '',
  ].join('\n');
  return new Response(body, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
}
