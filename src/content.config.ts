import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const blog = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/blog' }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    tags: z.array(z.string()).default([]),
    draft: z.boolean().default(false),
  }),
});

const notes = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/notes' }),
  schema: z.object({
    title: z.string(),
    course: z.string(),
    courseSlug: z.string(),
    lesson: z.string(),
    lessonOrder: z.number().default(99),
    dateLabel: z.string().default(''),
    teacher: z.string().default(''),
    summary: z.string().default(''),
    tags: z.array(z.string()).default([]),
    format: z.enum(['md']).default('md'),
  }),
});

const transcripts = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/transcripts' }),
  schema: z.object({
    title: z.string(),
    course: z.string(),
    courseSlug: z.string(),
    lesson: z.string(),
    lessonOrder: z.number().default(99),
    dateLabel: z.string().default(''),
    teacher: z.string().default(''),
    summary: z.string().default(''),
    charCount: z.number().default(0),
  }),
});

const research = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/research' }),
  schema: z.object({
    title: z.string(),
    category: z.string(),
    categorySlug: z.string(),
    order: z.number().default(99),
    dateLabel: z.string().default(''),
    version: z.string().default(''),
    summary: z.string().default(''),
    tags: z.array(z.string()).default([]),
    printPdf: z.string().default(''),
    downloads: z.array(z.object({
      label: z.string(),
      path: z.string(),
      filename: z.string().optional(),
    })).default([]),
  }),
});

export const collections = { blog, notes, transcripts, research };
