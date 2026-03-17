# Monitor Template System 🐼

A reusable template for building research monitoring dashboards. Design changes to the template propagate to all child sites. Content stays local to each site.

## Quick Start

### Build an existing site
```bash
python3 build.py --config sites/movement.json --output ../dashboard/
python3 build.py --config sites/plastics.json --output ../plastics-dashboard/
```

### Create a new monitor
1. Create a site config: `sites/mysite.json`
2. Create content directory: `sites/mysite/`
3. Add required content files (see below)
4. Build: `python3 build.py --config sites/mysite.json --output ../mysite-dashboard/`

## Architecture

```
monitor-template/
├── template.html          # Shared structural template (2700 lines)
├── build.py               # Build script — token replacement
├── README.md
└── sites/
    ├── movement.json      # MOVEMENTMonitor config
    ├── movement/          # Movement-specific content
    │   ├── about.html
    │   ├── ecosystem-fallback.js
    │   ├── extra.css
    │   ├── extra.js
    │   ├── candidates.js
    │   ├── forecast-events.js
    │   └── ... (26 files)
    ├── plastics.json      # PlasticMonitor config
    └── plastics/          # Plastics-specific content
        ├── about.html
        ├── ecosystem-fallback.js
        ├── extra.css
        ├── extra.js
        └── ... (27 files)
```

## Config Options (site.json)

| Key | Required | Example | Description |
|-----|----------|---------|-------------|
| `siteName` | ✅ | `"MOVEMENT"` | Display name (uppercase) |
| `siteSubtitle` | ✅ | `"Monitor"` | Appended to name in nav |
| `siteTitle` | ✅ | `"MOVEMENTMonitor — ..."` | HTML `<title>` |
| `accentColor` | ✅ | `"#00d4aa"` | Primary accent color |
| `accentSecondary` | ✅ | `"#00f5c4"` | Gradient end color |
| `successColor` | ✅ | `"#00d4aa"` | Success state color |
| `warningColor` | ✅ | `"#ffd93d"` | Warning state color |
| `dangerColor` | ✅ | `"#ff6b6b"` | Danger state color |
| `updatedDate` | ✅ | `"Mar 16, 2026"` | Last updated date |
| `navTabs` | ✅ | `[{"icon":"📡","label":"...","tab":"upcoming"}]` | Navigation tabs |

## Content Files (sites/<name>/)

| File | Required | Description |
|------|----------|-------------|
| `about.html` | ✅ | About page HTML content |
| `ecosystem-fallback.js` | ✅ | Fallback ecosystem data (orgs, funders) |
| `extra.css` | Optional | Site-specific CSS additions |
| `extra.js` | Optional | Site-specific JS functions |
| `category-filters.html` | Optional | Category filter dropdown HTML |
| `candidates.js` | Optional | Candidate/case data |
| `forecast-events.js` | Optional | Forecast events data |
| `forecast-fallback.js` | Optional | Forecast fallback data |
| `inline-cases.js` | Optional | Inline case data |
| ... | | See existing sites for full list |

## How Template Updates Work

1. Edit `template.html` for structural/design changes
2. Rebuild ALL sites:
   ```bash
   python3 build.py --config sites/movement.json --output ../dashboard/
   python3 build.py --config sites/plastics.json --output ../plastics-dashboard/
   ```
3. Test each site
4. Push to GitHub

**Content stays untouched** — categories, case data, about pages, and ecosystem data are defined per-site and won't be affected by template changes.

## Data Files (per site, not in template)

Each monitor loads these from its own directory:
- `cases.json` — Case/movement data
- `enriched.json` — Enriched case metadata
- `ecosystem.json` — Ecosystem organizations and funders

These are NOT part of the template — they live in each site's deployment directory.

## Built by PandaClaw 🐼 for Benjamin Von Wong
