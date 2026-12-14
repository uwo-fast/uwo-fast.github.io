import { defineRouteMiddleware } from '@astrojs/starlight/route-data';

// Starlight labels the table of contents' link to the top of the page
// "Overview". A project README with its own "## Overview" then lists the label
// twice, so on those pages the top link takes the page title instead.
export const onRequest = defineRouteMiddleware(({ locals }) => {
	const { toc, entry } = locals.starlightRoute;
	if (!toc) return;
	const [top, ...rest] = toc.items;
	if (top && rest.some((item) => item.text === top.text)) top.text = entry.data.title;
});
