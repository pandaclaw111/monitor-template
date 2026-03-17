# Monitor Template System

A build system that generates themed monitor dashboards from a shared template. Extracts ~93% identical code into a single `template.html` and uses site-specific config files for customization.

## Quick Start

```bash
# Build MOVEMENTMonitor
python3 build.py --config sites/movement.json --output ../dashboard/

# Build PlasticMonitor
python3 build.py --config sites/plastics.json --output ../plastics-dashboard/
```

## How It Works

1. **`template.html`** — The shared structural template (~2700 lines) containing all CSS, HTML structure, and JS functions common to all monitors
2. **`sites/<name>.json`** — Config file pointing to site-specific content files
3. **`sites/<name>/`** — Directory containing extracted site-specific content (about page, data files, extra CSS/JS, etc.)
4. **`build.py`** — Reads template + config, replaces `{{TOKENS}}`, writes output `index.html`

## Creating a New Monitor

1. Create a new config directory:
```bash
mkdir -p sites/mymonitor
```

2. Create site-specific content files (copy from an existing site as starting point):
```bash
cp -r sites/movement/* sites/mymonitor/
```

3. Create a config JSON:
```json
{
  "siteName": "MY",
  "siteSubtitle": "Monitor",
  "siteTitle": "MYMonitor — Tagline Here",
  "accentColor": "#ff6b6b",
  "accentSecondary": "#ff8e8e",
  "successColor": "#22c55e",
  "warningColor": "#ffd93d",
  "dangerColor": "#ff6b6b",
  "updatedDate": "Mar 2026",
  "navTabs": [
    {"icon": "📡", "label": "Active", "tab": "upcoming"},
    {"icon": "📚", "label": "History", "tab": "cases"},
    {"icon": "🌐", "label": "Ecosystem", "tab": "ecosystem"},
    {"icon": "📊", "label": "Scoring", "tab": "methodology"}
  ],
  "aboutContent": "mymonitor/about.html",
  "ecosystemFallback": "mymonitor/ecosystem-fallback.js",
  ...
}
```

4. Edit the site-specific files to match your topic
5. Build: `python3 build.py --config sites/mymonitor.json --output /path/to/output/`

## Config Options

### Core Settings
| Key | Description | Example |
|-----|-------------|---------|
| `siteName` | Short name (appears in nav logo) | `"MOVEMENT"` |
| `siteSubtitle` | Appears after name in nav | `"Monitor"` |
| `siteTitle` | Full `<title>` tag | `"MOVEMENTMonitor — Tagline"` |
| `updatedDate` | Shown in nav bar | `"Mar 16, 2026"` |

### Theme Colors
| Key | Description | Example |
|-----|-------------|---------|
| `accentColor` | Primary accent (CSS `--accent`) | `"#00d4aa"` |
| `accentSecondary` | Gradient end color | `"#00f5c4"` |
| `successColor` | Success indicators | `"#00d4aa"` |
| `warningColor` | Warning indicators | `"#ffd93d"` |
| `dangerColor` | Danger/error indicators | `"#ff6b6b"` |

### Navigation
| Key | Description |
|-----|-------------|
| `navTabs` | Array of `{icon, label, tab}` objects |

### Content Files (paths relative to config dir)
| Key | Description |
|-----|-------------|
| `aboutContent` | HTML for the about/landing page |
| `ecosystemFallback` | JS object for fallback ecosystem data |
| `categoryFiltersFile` | HTML for category filter dropdown (empty = no filter) |
| `filterStatusFile` | HTML for status filter options |
| `filterTagFile` | HTML for tag filter options |
| `ecoFilterTagsFile` | HTML for ecosystem filter buttons |
| `sortButtonsFile` | HTML for sort bar buttons |
| `upcomingHeaderFile` | HTML for the upcoming page hero card |
| `footerFile` | HTML for footer content |
| `extraCss` | Additional CSS (site-specific styles) |
| `extraJs` | Additional JS functions (e.g., `getCategoryForCase`) |

### Data Files (JS object/array literals)
| Key | Description |
|-----|-------------|
| `movementLanguageFile` | Language/slogan data for movements |
| `interventionWindowsFile` | Intervention window events |
| `inlineCasesFile` | Inline case data (2026+ entries) |
| `candidatesFile` | High-priority candidate movements |
| `priorityMovementsFile` | Priority movement analysis |
| `keyActorsFile` | Key actor profiles |
| `historicalPatternsFile` | Historical pattern matching |
| `deployBadgeConfigFile` | Deploy badge overrides |
| `trajectoryConfigFile` | Trajectory arrow overrides |
| `forecastEventsFile` | Forecast timeline events |
| `forecastFallbackFile` | Fallback enriched data for forecasts |
| `stillActiveIdsFile` | Array of still-active case IDs |

### Modal Files
| Key | Description |
|-----|-------------|
| `researchModalFile` | HTML for research request modal |
| `researchModalJsFile` | JS for research modal functionality |
| `reportModalJsFile` | JS for report form functionality |
| `reportSubtitle` | Subtitle text in report modal |

## Adding Shared Features

Edit `template.html` directly. Changes will apply to all monitors on next build. The template uses `{{TOKENS}}` as placeholders — add new tokens as needed and update `build.py` to handle them.

## Adding Site-Specific Features

1. Add any site-specific CSS to `sites/<name>/extra.css`
2. Add any site-specific JS functions to `sites/<name>/extra.js`
3. These get injected at designated points in the template

## Template Token Reference

| Token | Replaced By |
|-------|-------------|
| `{{SITE_NAME}}` | Config `siteName` |
| `{{SITE_SUBTITLE}}` | Config `siteSubtitle` |
| `{{SITE_TITLE}}` | Config `siteTitle` |
| `{{ACCENT_COLOR}}` | Config `accentColor` |
| `{{ACCENT_SECONDARY}}` | Config `accentSecondary` |
| `{{SUCCESS_COLOR}}` | Config `successColor` |
| `{{WARNING_COLOR}}` | Config `warningColor` |
| `{{DANGER_COLOR}}` | Config `dangerColor` |
| `{{NAV_TABS}}` | Generated from `navTabs` array |
| `{{UPDATED_DATE}}` | Config `updatedDate` |
| `{{ABOUT_CONTENT}}` | Contents of about HTML file |
| `{{ECOSYSTEM_FALLBACK}}` | Contents of ecosystem fallback JS |
| `{{CATEGORY_FILTERS}}` | Contents of category filters HTML |
| `{{EXTRA_CSS}}` | Contents of extra CSS file |
| `{{EXTRA_JS}}` | Contents of extra JS file |
| ... | (and many more data tokens) |

## Color System

The build script handles color replacement in two ways:

1. **CSS Custom Properties**: `--accent`, `--success`, `--warning`, `--danger` are set directly
2. **Hardcoded Colors**: The template uses movement colors (`#00d4aa`, `#00f5c4`) as the base. When building for a different theme, `build.py` automatically replaces these hex values AND their `rgba()` equivalents throughout the entire file.

## File Structure

```
monitor-template/
├── template.html          # Shared template (~2700 lines)
├── build.py               # Build script
├── extract.py             # One-time extraction from originals
├── create_template.py     # One-time template creation
├── README.md
└── sites/
    ├── movement.json      # MOVEMENTMonitor config
    ├── movement/          # Movement-specific content
    │   ├── about.html
    │   ├── ecosystem-fallback.js
    │   ├── inline-cases.js
    │   ├── candidates.js
    │   ├── extra.css
    │   ├── extra.js
    │   └── ...
    ├── plastics.json      # PlasticMonitor config
    └── plastics/          # Plastics-specific content
        ├── about.html
        ├── ecosystem-fallback.js
        ├── category-filters.html
        ├── extra.css
        ├── extra.js (getCategoryForCase, etc.)
        └── ...
```
