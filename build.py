#!/usr/bin/env python3
"""
Monitor Template Build System
Generates site-specific monitor dashboards from a shared template.

Usage:
  python3 build.py --config sites/movement.json --output ../dashboard/
  python3 build.py --config sites/plastics.json --output ../plastics-dashboard/
"""

import argparse
import json
import os
import re
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def load_file(path):
    """Load a file relative to the config file's directory or script dir."""
    if os.path.isabs(path):
        full = path
    else:
        full = os.path.join(SCRIPT_DIR, path)
    with open(full, 'r', encoding='utf-8') as f:
        return f.read()


def hex_to_rgb(hex_color):
    """Convert #RRGGBB to (R,G,B) tuple."""
    h = hex_color.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def replace_rgba_colors(html, old_hex, new_hex):
    """Replace rgba(R,G,B,...) patterns for a specific color."""
    old_r, old_g, old_b = hex_to_rgb(old_hex)
    new_r, new_g, new_b = hex_to_rgb(new_hex)
    # Match rgba(R,G,B with optional spaces
    pattern = rf'rgba\(\s*{old_r}\s*,\s*{old_g}\s*,\s*{old_b}\s*,'
    replacement = f'rgba({new_r},{new_g},{new_b},'
    return re.sub(pattern, replacement, html)


def replace_hex_colors(html, old_hex, new_hex):
    """Replace hex color references (case-insensitive)."""
    return html.replace(old_hex, new_hex)


def build_nav_tabs(tabs):
    """Generate nav tab HTML from config."""
    parts = []
    for tab in tabs:
        parts.append(
            f'  <button class="nav-tab" data-tab="{tab["tab"]}">'
            f'{tab["icon"]} {tab["label"]}</button>'
        )
    return '\n'.join(parts)


def build(config_path, output_dir):
    # Load config
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    config_dir = os.path.dirname(os.path.abspath(config_path))

    # Load template
    template_path = os.path.join(SCRIPT_DIR, 'template.html')
    html = load_file(template_path)

    # --- Simple token replacements ---
    html = html.replace('{{SITE_NAME}}', config['siteName'])
    html = html.replace('{{SITE_NAME_LOWER}}', config.get('siteNameLower', config['siteName'].lower()))
    html = html.replace('{{SITE_SUBTITLE}}', config.get('siteSubtitle', 'Monitor'))
    html = html.replace('{{SITE_TITLE}}', config['siteTitle'])
    html = html.replace('{{UPDATED_DATE}}', config.get('updatedDate', 'Mar 16, 2026'))

    # --- Color replacements ---
    # First replace the CSS custom properties in :root
    accent = config['accentColor']
    accent_secondary = config['accentSecondary']
    success = config.get('successColor', accent)
    warning = config.get('warningColor', '#ffd93d')
    danger = config.get('dangerColor', '#ff6b6b')

    html = html.replace('{{ACCENT_COLOR}}', accent)
    html = html.replace('{{ACCENT_SECONDARY}}', accent_secondary)
    html = html.replace('{{SUCCESS_COLOR}}', success)
    html = html.replace('{{WARNING_COLOR}}', warning)
    html = html.replace('{{DANGER_COLOR}}', danger)

    # Global rgba color replacements (template uses movement colors as base)
    # Replace movement accent rgba(0,212,170,...) with target accent
    base_accent = '#00d4aa'
    base_secondary = '#00f5c4'
    if accent != base_accent:
        html = replace_rgba_colors(html, base_accent, accent)
        html = replace_hex_colors(html, base_accent, accent)
    if accent_secondary != base_secondary:
        html = replace_hex_colors(html, base_secondary, accent_secondary)
        html = replace_rgba_colors(html, base_secondary, accent_secondary)

    # --- Nav tabs ---
    if config.get('navTabs'):
        nav_html = build_nav_tabs(config['navTabs'])
        html = html.replace('{{NAV_TABS}}', nav_html)

    # --- Load content files ---
    def load_content_file(key, default=''):
        """Load a content file referenced in config."""
        path = config.get(key)
        if not path:
            return default
        # Resolve relative to config dir
        if not os.path.isabs(path):
            full = os.path.join(config_dir, path)
            if not os.path.exists(full):
                full = os.path.join(SCRIPT_DIR, path)
        else:
            full = path
        if os.path.exists(full):
            with open(full, 'r', encoding='utf-8') as f:
                return f.read()
        print(f"  Warning: Content file not found: {full}", file=sys.stderr)
        return default

    # About content
    about = load_content_file('aboutContent')
    html = html.replace('{{ABOUT_CONTENT}}', about)

    # Ecosystem fallback data
    eco_fallback = load_content_file('ecosystemFallback', '{}')
    html = html.replace('{{ECOSYSTEM_FALLBACK}}', eco_fallback.strip())

    # Category filters HTML
    cat_filters = load_content_file('categoryFiltersFile', '')
    html = html.replace('{{CATEGORY_FILTERS}}', cat_filters)

    # Filter status options
    filter_status = load_content_file('filterStatusFile', '')
    html = html.replace('{{FILTER_STATUS_OPTIONS}}', filter_status)

    # Filter tag options
    filter_tag = load_content_file('filterTagFile', '')
    html = html.replace('{{FILTER_TAG_OPTIONS}}', filter_tag)

    # Eco filter tags
    eco_filters = load_content_file('ecoFilterTagsFile', '')
    html = html.replace('{{ECO_FILTER_TAGS}}', eco_filters)

    # Sort buttons
    sort_buttons = load_content_file('sortButtonsFile', '')
    html = html.replace('{{SORT_BUTTONS}}', sort_buttons)

    # Extra CSS
    extra_css = load_content_file('extraCss', '')
    html = html.replace('{{EXTRA_CSS}}', extra_css)

    # Extra JS functions
    extra_js = load_content_file('extraJs', '')
    html = html.replace('{{EXTRA_JS}}', extra_js)

    # Movement language data
    mvt_language = load_content_file('movementLanguageFile', '{}')
    html = html.replace('{{MOVEMENT_LANGUAGE}}', mvt_language.strip())

    # Intervention windows
    int_windows = load_content_file('interventionWindowsFile', '[]')
    html = html.replace('{{INTERVENTION_WINDOWS}}', int_windows.strip())

    # Inline cases 2026
    inline_cases = load_content_file('inlineCasesFile', '[]')
    html = html.replace('{{INLINE_CASES}}', inline_cases.strip())

    # Candidates
    candidates = load_content_file('candidatesFile', '[]')
    html = html.replace('{{CANDIDATES}}', candidates.strip())

    # Priority movements
    priority = load_content_file('priorityMovementsFile', '[]')
    html = html.replace('{{PRIORITY_MOVEMENTS}}', priority.strip())

    # Key actors
    key_actors = load_content_file('keyActorsFile', '[]')
    html = html.replace('{{KEY_ACTORS}}', key_actors.strip())

    # Historical patterns
    patterns = load_content_file('historicalPatternsFile', '[]')
    html = html.replace('{{HISTORICAL_PATTERNS}}', patterns.strip())

    # Deploy badge config
    deploy_cfg = load_content_file('deployBadgeConfigFile', '{}')
    html = html.replace('{{DEPLOY_BADGE_CONFIG}}', deploy_cfg.strip())

    # Trajectory config
    traj_cfg = load_content_file('trajectoryConfigFile', '{}')
    html = html.replace('{{TRAJECTORY_CONFIG}}', traj_cfg.strip())

    # Forecast events
    forecast = load_content_file('forecastEventsFile', '{}')
    html = html.replace('{{FORECAST_EVENTS}}', forecast.strip())

    # Forecast fallback data
    forecast_fallback = load_content_file('forecastFallbackFile', '{}')
    html = html.replace('{{FORECAST_FALLBACK_DATA}}', forecast_fallback.strip())

    # Still active IDs
    still_active = load_content_file('stillActiveIdsFile', '[]')
    html = html.replace('{{STILL_ACTIVE_IDS}}', still_active.strip())

    # Upcoming header
    upcoming_header = load_content_file('upcomingHeaderFile', '')
    html = html.replace('{{UPCOMING_HEADER}}', upcoming_header)

    # Footer content
    footer = config.get('footerHtml', '')
    if not footer:
        footer = load_content_file('footerFile', f'<p>🐼 {config["siteName"]}{config.get("siteSubtitle","Monitor")} · March 2026</p>')
    html = html.replace('{{FOOTER_CONTENT}}', footer)

    # Report modal subtitle
    report_sub = config.get('reportSubtitle', "Help us keep the data accurate. Paste a link, share a fact, or describe what's wrong.")
    html = html.replace('{{REPORT_SUBTITLE}}', report_sub)

    # Research modal HTML (from file or default)
    research_html = load_content_file('researchModalFile', '')
    html = html.replace('{{RESEARCH_MODAL_HTML}}', research_html)

    # Research modal JS
    research_js = load_content_file('researchModalJsFile', '')
    html = html.replace('{{RESEARCH_MODAL_JS}}', research_js)

    # Report modal JS
    report_js = load_content_file('reportModalJsFile', '')
    html = html.replace('{{REPORT_MODAL_JS}}', report_js)

    # --- Write output ---
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'index.html')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"✅ Built {output_path} ({len(html)} bytes, {html.count(chr(10))+1} lines)")

    # Warn about any remaining tokens
    remaining = re.findall(r'\{\{[A-Z_]+\}\}', html)
    if remaining:
        unique = sorted(set(remaining))
        print(f"  ⚠️  Unreplaced tokens: {', '.join(unique)}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description='Build a monitor dashboard from template')
    parser.add_argument('--config', required=True, help='Path to site config JSON')
    parser.add_argument('--output', required=True, help='Output directory')
    args = parser.parse_args()

    config_path = args.config
    if not os.path.isabs(config_path):
        config_path = os.path.join(SCRIPT_DIR, config_path)

    output_dir = args.output
    if not os.path.isabs(output_dir):
        output_dir = os.path.join(os.getcwd(), output_dir)

    print(f"🔨 Building from {config_path} → {output_dir}")
    build(config_path, output_dir)


if __name__ == '__main__':
    main()
