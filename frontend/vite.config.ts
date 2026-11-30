// vite.config.ts
// Description: Vite + SvelteKit config. Builds a static SPA into build/ (FastAPI serves it)
//              and proxies /api to the FastAPI dev server during development.
// Authors: Group 12 (Will Godderz et al.)
// Created: 2026-11-30
import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

export default defineConfig({
	plugins: [
		sveltekit({
			compilerOptions: {
				// Force runes mode for the project, except for libraries. Can be removed in svelte 6.
				runes: ({ filename }) =>
					filename.split(/[/\\]/).includes('node_modules') ? undefined : true
			},
			// 200.html is the SPA shell FastAPI falls back to for any unknown path
			adapter: adapter({ fallback: '200.html' })
		})
	],
	server: {
		proxy: {
			'/api': 'http://localhost:8000'
		}
	}
});
