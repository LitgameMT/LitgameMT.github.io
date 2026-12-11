import { defineConfig } from 'astro/config';
import remarkMath from 'remark-math';
import remarkGfm from 'remark-gfm';
import rehypeKatex from 'rehype-katex';

const base = process.env.SITE_BASE || '/';
const site = process.env.SITE_URL || 'https://litgamemt.github.io';

function rehypePrefixBase() {
  return (tree) => {
    if (!base || base === '/') return;
    const prefix = base.endsWith('/') ? base.slice(0, -1) : base;
    const walk = (node) => {
      if (!node || typeof node !== 'object') return;
      if (node.type === 'element' && node.properties) {
        for (const attr of ['src', 'href']) {
          const val = node.properties[attr];
          if (typeof val === 'string' && val.startsWith('/note-assets/')) {
            node.properties[attr] = prefix + val;
          }
        }
      }
      if (Array.isArray(node.children)) node.children.forEach(walk);
    };
    walk(tree);
  };
}

export default defineConfig({
  site,
  base,
  output: 'static',
  markdown: {
    remarkPlugins: [
      [remarkGfm, { singleTilde: false }],
      remarkMath,
    ],
    rehypePlugins: [
      [rehypeKatex, { strict: false, trust: true }],
      rehypePrefixBase,
    ],
    shikiConfig: {
      theme: 'github-light',
      wrap: true,
    },
  },
});
