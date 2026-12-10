---
name: identity-brain site
status: final
updated: 2026-12-08
colors:
  primary: 'oklch(0.49 0.24 273)'
  primary-dark-mode: 'oklch(0.67 0.2 278)'
  track-library: '#2d6a4f'
  track-proving-ground: '#40916c'
  track-expertise: '#52525b'
  track-governed-brain: '#f59e0b'
typography:
  body:
    fontFamily: Geist
  heading:
    fontFamily: Geist
  mono:
    fontFamily: Geist Mono
---

# identity-brain site — Design

## Brand & Style

[ASSUMPTION] Keep the current look: James's complaint was about what the site says, not how
it looks. Calm, technical, documentation-first. The concept map is the one illustrative
element; everything else stays typographic.

## Colors

The existing Docusaurus primary (`site/src/css/custom.css`, a purple at `{colors.primary}`,
lighter in dark mode `{colors.primary-dark-mode}`). Track colours come from the README
diagram and are used only for track labels and concept-map nodes, always beside text.

## Typography

Geist for text and headings, Geist Mono for code and paths: unchanged from today.

## Layout & Spacing

Docusaurus defaults. The home page uses a single centred column of about 960px.

## Components

- **Concept map node:** rounded rectangle, track colour border when the node belongs to a
  track, neutral otherwise.
- **Desk link:** text link plus a small marker ("external", "local only").
- **Door card:** a bordered card with a title, a sentence and an arrow link.

## Do's and Don'ts

- Do keep the page typographic; one diagram is enough.
- Don't put metrics, audits or claim-versus-measured tables on the home page.
- Don't show status, counts or progress anywhere on the site.
