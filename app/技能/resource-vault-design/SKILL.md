---
name: resource-vault-design
description: Apply the user's minimalist design constraints when creating or refining the Resource Vault single-file HTML resource search interface.
---

# Resource Vault design constraints

Use these user-supplied rules for the Resource Vault interface. The named design teams describe inspirations supplied by the user, not verified provenance or installed upstream packages.

- Use HTML5, Tailwind CSS through CDN, and vanilla JavaScript in one runnable HTML file. Include critical CSS locally so the layout and interactions also work when the CDN is unavailable.
- Use a modern system sans-serif stack, 600-weight headings, 400-weight body text, strong type hierarchy, left-aligned lists, and generous white space. Use multiples of 8px for spacing and fixed layout widths.
- Use 4px or 6px radii, fine neutral borders, and subtle layered shadows: 0 1px 3px rgba(0,0,0,.05), 0 1px 2px rgba(0,0,0,.03).
- Use neutral surfaces and only one restrained accent for primary actions or resource tags. Never use linear or radial gradients, including skeleton shimmer.
- Give clickable elements transition: all .2s ease and restrained hover feedback. Preserve a visible keyboard focus ring.
- Provide a gray skeleton with a moving translucent solid sheen, fade-in result cards, reduced-motion support, and the / shortcut to focus global search without intercepting typing in inputs.
- Before the final resource-acquisition dialog, no visible surface or accessible label may contain the user's prohibited storage-service words or provider names. Reveal provider identity only after an explicit resource-acquisition action.
- Render locally embedded JSON mock data, support categories including movies, study, and examination preparation, and avoid any backend or administration interface.
- Distinguish mock records and unverified links honestly. Never invent a purportedly valid provider share URL. Validate outbound URLs and open them only on explicit user action.
- Verify responsive layout, keyboard navigation, search, empty state, filters, sorting, bookmarks, theme, modal focus/escape behavior, and visible-word restrictions before delivery.
