import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { glob } from 'astro/loaders';
import { docsLoader } from '@astrojs/starlight/loaders';
import { docsSchema } from '@astrojs/starlight/schema';

export const collections = {
	// The recruiting posters' sources, copied from uwo-fast/uwo-fast by
	// scripts/fetch-signs.sh. Only the fields the /join/ page shows are checked.
	posters: defineCollection({
		loader: glob({ pattern: '*.md', base: './src/data/posters' }),
		schema: z.looseObject({
			title: z.string(),
			slug: z.string(),
			status: z.string(),
			eyebrow: z.string(),
			subtitle: z.string(),
			hero: z.looseObject({
				image: z.string().optional(),
				panels: z.array(z.looseObject({ image: z.string().optional() })).optional(),
			}),
			work: z.array(z.string()),
			looking_for: z.array(z.string()),
			apply: z.looseObject({ url: z.string(), text: z.string(), details: z.array(z.string()).optional() }),
		}),
	}),
	docs: defineCollection({
		loader: docsLoader(),
		schema: docsSchema({
			// Lab signs and equipment records carry these in their front matter
			// (scripts/fetch-signs.sh copies them from uwo-fast/uwo-fast).
			extend: z.object({
				kind: z.enum(['sign', 'equipment']).optional(),
				status: z.string().optional(),
				version: z.string().optional(),
				review_owner: z.string().optional(),
				record_owner: z.string().optional(),
				equipment: z.string().optional(),
				last_updated: z.string().optional(),
				source: z.string().optional(),
			}),
		}),
	}),
};
