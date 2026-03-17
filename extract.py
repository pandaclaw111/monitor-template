#!/usr/bin/env python3
"""
Extract site-specific content from existing monitor dashboards into template parts.
Run once to bootstrap the template system.
"""
import os
import re
import json

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.dirname(SCRIPT_DIR)


def read_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"  Wrote {path} ({len(content)} bytes)")


def extract_between(text, start_marker, end_marker, include_markers=False):
    """Extract content between two markers."""
    s = text.find(start_marker)
    if s == -1:
        return None
    if include_markers:
        e = text.find(end_marker, s + len(start_marker))
        if e == -1:
            return None
        return text[s:e + len(end_marker)]
    else:
        s += len(start_marker)
        e = text.find(end_marker, s)
        if e == -1:
            return None
        return text[s:e]


def extract_js_object(text, var_name):
    """Extract a JS object/array assignment: const VAR_NAME = {...} or [...]"""
    # Find the assignment
    patterns = [
        rf'const\s+{var_name}\s*=\s*',
        rf'let\s+{var_name}\s*=\s*',
        rf'var\s+{var_name}\s*=\s*',
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            start = m.end()
            # Find the balanced end
            if text[start] in '{[':
                depth = 0
                i = start
                opener = text[start]
                closer = '}' if opener == '{' else ']'
                while i < len(text):
                    ch = text[i]
                    if ch == opener:
                        depth += 1
                    elif ch == closer:
                        depth -= 1
                        if depth == 0:
                            return text[start:i+1]
                    elif ch in ('"', "'", '`'):
                        # Skip strings
                        quote = ch
                        i += 1
                        while i < len(text) and text[i] != quote:
                            if text[i] == '\\':
                                i += 1
                            i += 1
                    i += 1
            break
    return None


def extract_about_page(html):
    """Extract the about page content (inside page-about div)."""
    marker_start = '<div class="page active" id="page-about">'
    # Can also be without active
    if marker_start not in html:
        marker_start = '<div class="page" id="page-about">'
    
    s = html.find(marker_start)
    if s == -1:
        return None
    
    s += len(marker_start)
    # Find matching closing div by counting depth
    depth = 1
    i = s
    while i < len(html) and depth > 0:
        if html[i:i+5] == '<div ':
            depth += 1
        elif html[i:i+4] == '<div>':
            depth += 1
        elif html[i:i+6] == '</div>':
            depth -= 1
        i += 1
    
    # i points to char after last '>'
    return html[s:i-6].strip()  # Remove the closing </div>


def extract_site(name, html_path, out_dir):
    print(f"\n{'='*60}")
    print(f"Extracting {name} from {html_path}")
    print(f"{'='*60}")
    
    html = read_file(html_path)
    
    # About page content
    about = extract_about_page(html)
    if about:
        write_file(os.path.join(out_dir, 'about.html'), about)
    
    # Ecosystem fallback
    eco = extract_js_object(html, 'ECOSYSTEM_FALLBACK')
    if eco:
        write_file(os.path.join(out_dir, 'ecosystem-fallback.js'), eco)
    
    # Movement language data
    mvt = extract_js_object(html, 'MOVEMENT_LANGUAGE')
    if mvt:
        write_file(os.path.join(out_dir, 'movement-language.js'), mvt)
    
    # Intervention windows
    iw = extract_js_object(html, 'INTERVENTION_WINDOWS')
    if iw:
        write_file(os.path.join(out_dir, 'intervention-windows.js'), iw)
    
    # Inline cases 2026
    ic = extract_js_object(html, 'INLINE_CASES_2026')
    if ic:
        write_file(os.path.join(out_dir, 'inline-cases.js'), ic)
    
    # Candidates
    cand = extract_js_object(html, 'CANDIDATES')
    if cand:
        write_file(os.path.join(out_dir, 'candidates.js'), cand)
    
    # Priority movements
    pm = extract_js_object(html, 'PRIORITY_MOVEMENTS')
    if pm:
        write_file(os.path.join(out_dir, 'priority-movements.js'), pm)
    
    # Key actors
    ka = extract_js_object(html, 'KEY_ACTORS')
    if ka:
        write_file(os.path.join(out_dir, 'key-actors.js'), ka)
    
    # Historical patterns
    hp = extract_js_object(html, 'HISTORICAL_PATTERNS')
    if hp:
        write_file(os.path.join(out_dir, 'historical-patterns.js'), hp)
    
    # Deploy badge config
    dbc = extract_js_object(html, 'DEPLOY_BADGE_CONFIG')
    if dbc:
        write_file(os.path.join(out_dir, 'deploy-badge-config.js'), dbc)
    
    # Trajectory config
    tc = extract_js_object(html, 'TRAJECTORY_CONFIG')
    if tc:
        write_file(os.path.join(out_dir, 'trajectory-config.js'), tc)
    
    # Forecast events
    fe = extract_js_object(html, 'FORECAST_EVENTS')
    if fe:
        write_file(os.path.join(out_dir, 'forecast-events.js'), fe)
    
    # Forecast fallback data
    ffd = extract_js_object(html, 'FORECAST_FALLBACK_DATA')
    if ffd:
        write_file(os.path.join(out_dir, 'forecast-fallback.js'), ffd)
    
    # Still active IDs
    said = extract_js_object(html, 'STILL_ACTIVE_IDS')
    if said:
        write_file(os.path.join(out_dir, 'still-active-ids.js'), said)
    
    # Extract filter-status options
    m = re.search(r'<select id="filter-status">(.*?)</select>', html, re.DOTALL)
    if m:
        write_file(os.path.join(out_dir, 'filter-status.html'), m.group(1).strip())
    
    # Extract filter-tag options
    m = re.search(r'<select id="filter-tag">(.*?)</select>', html, re.DOTALL)
    if m:
        write_file(os.path.join(out_dir, 'filter-tag.html'), m.group(1).strip())
    
    # Extract category filter dropdown (plastics has it, movement doesn't)
    m = re.search(r'<select id="filter-category">(.*?)</select>', html, re.DOTALL)
    if m:
        category_html = f'    <select id="filter-category">{m.group(1)}</select>'
        write_file(os.path.join(out_dir, 'category-filters.html'), category_html)
    else:
        write_file(os.path.join(out_dir, 'category-filters.html'), '')
    
    # Eco filter tags
    m = re.search(r'<div class="eco-filters">(.*?)</div>\s*\n\s*<div class="eco-tabs">', html, re.DOTALL)
    if m:
        eco_inner = m.group(1).strip()
        # Extract just the filter-tag buttons (not the search input)
        buttons = re.findall(r'<button class="eco-filter-tag.*?</button>', eco_inner)
        write_file(os.path.join(out_dir, 'eco-filter-tags.html'), '\n    '.join(buttons))
    
    # Sort buttons
    m = re.search(r'<div class="filters"[^>]*id="sort-bar"[^>]*>(.*?)</div>', html, re.DOTALL)
    if not m:
        m = re.search(r'<div class="filters" style="margin-bottom:8px;">(.*?)</div>', html, re.DOTALL)
    if m:
        write_file(os.path.join(out_dir, 'sort-buttons.html'), m.group(1).strip())
    
    # Upcoming page header card
    upcoming_start = '<div class="page" id="page-upcoming">'
    if upcoming_start in html:
        s = html.find(upcoming_start)
        # Get from start to the first section div
        upcoming_content = html[s+len(upcoming_start):]
        # Get the first card (header)
        card_end = upcoming_content.find('</div>\n\n')
        if card_end == -1:
            card_end = upcoming_content.find('<!-- SECTION 2')
        if card_end > 0:
            header = upcoming_content[:card_end+6].strip()
            # Find the first div closing properly
            first_card_end = upcoming_content.find('\n  </div>')
            if first_card_end > 0:
                header = upcoming_content[:first_card_end + 9].strip()
        write_file(os.path.join(out_dir, 'upcoming-header.html'), header)
    
    # Footer
    m = re.search(r'<footer class="footer">(.*?)</footer>', html, re.DOTALL)
    if m:
        write_file(os.path.join(out_dir, 'footer.html'), m.group(1).strip())
    
    # Research modal HTML
    m = re.search(r'(<div class="research-modal-overlay".*?</div>\s*</div>)', html, re.DOTALL)
    if m:
        write_file(os.path.join(out_dir, 'research-modal.html'), m.group(1).strip())
    
    # Research modal JS - find the script block right after research modal
    research_start = '// ===== RESEARCH REQUEST FUNCTIONALITY ====='
    if research_start in html:
        s = html.find(research_start)
        # Find the enclosing script tag boundaries
        script_end = html.find('</script>', s)
        if script_end > 0:
            write_file(os.path.join(out_dir, 'research-modal.js'), html[s:script_end].strip())
    
    # Report modal JS
    report_start = '// ===== REPORT FORM FUNCTIONALITY ====='
    if report_start in html:
        s = html.find(report_start)
        script_end = html.find('</script>', s)
        if script_end > 0:
            write_file(os.path.join(out_dir, 'report-modal.js'), html[s:script_end].strip())
    
    # Extra CSS specific to this site (plastics has extra filter styles)
    if 'filter-category' in html and name == 'plastics':
        # Plastics has a media query for filters that movement doesn't
        extra_css = '@media (max-width: 600px) { .filters select, .filters input[type=search] { width: 100%; min-width: 0; flex: 1 1 calc(50% - 4px); font-size: 11px; } .filters { gap: 6px; } }'
        write_file(os.path.join(out_dir, 'extra.css'), extra_css)
    else:
        write_file(os.path.join(out_dir, 'extra.css'), '')
    
    # Extra JS for plastics-specific functions
    extra_js_parts = []
    for func_name in ['getCategoryForCase', 'getRegionGroupEnhanced', 'updateActiveFilterCount', 'getStatusForCase']:
        # Find function definition
        pat = rf'function\s+{func_name}\s*\('
        m = re.search(pat, html)
        if m:
            start = m.start()
            # Find end of function by brace matching
            brace_start = html.find('{', start)
            if brace_start >= 0:
                depth = 0
                i = brace_start
                while i < len(html):
                    if html[i] == '{':
                        depth += 1
                    elif html[i] == '}':
                        depth -= 1
                        if depth == 0:
                            extra_js_parts.append(html[start:i+1])
                            break
                    elif html[i] in ('"', "'", '`'):
                        quote = html[i]
                        i += 1
                        while i < len(html) and html[i] != quote:
                            if html[i] == '\\':
                                i += 1
                            i += 1
                    i += 1
    
    if extra_js_parts:
        write_file(os.path.join(out_dir, 'extra.js'), '\n\n'.join(extra_js_parts))
    else:
        write_file(os.path.join(out_dir, 'extra.js'), '')
    
    print(f"\n✅ Extracted {name} site data")


if __name__ == '__main__':
    # Extract movement site data
    extract_site(
        'movement',
        os.path.join(WORKSPACE, 'dashboard/index.html.bak'),
        os.path.join(SCRIPT_DIR, 'sites/movement')
    )
    
    # Extract plastics site data
    extract_site(
        'plastics',
        os.path.join(WORKSPACE, 'plastics-dashboard/index.html.bak'),
        os.path.join(SCRIPT_DIR, 'sites/plastics')
    )
