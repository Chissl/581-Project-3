// spotlight.js
// Description: Cursor spotlight for elements marked with data-spot. One shared
//              listener writes the pointer position into --mx / --my on whatever
//              data-spot element is under the mouse; global.css does the glow.
// Outputs: returns a cleanup function that removes the listener
// Authors: Group 12 (Will Godderz et al.)
// Created: 2026-12-03

export function initSpotlight() {
	function onMove(e) {
		const el = e.target.closest?.('[data-spot]');
		if (!el) return;
		const r = el.getBoundingClientRect();
		el.style.setProperty('--mx', `${e.clientX - r.left}px`);
		el.style.setProperty('--my', `${e.clientY - r.top}px`);
	}
	document.addEventListener('pointermove', onMove, { passive: true });
	return () => document.removeEventListener('pointermove', onMove);
}
