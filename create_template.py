#!/usr/bin/env python3
"""
Create template.html from the movement monitor index.html.
Replaces site-specific content with {{TOKENS}}.
"""
import os
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.dirname(SCRIPT_DIR)


def read_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def write_file(path, content):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Wrote {path} ({len(content)} bytes, {content.count(chr(10))+1} lines)")


def find_balanced_end(text, start, opener='{', closer='}'):
    """Find the end of a balanced block starting from start."""
    depth = 0
    i = start
    while i < len(text):
        ch = text[i]
        if ch == opener:
            depth += 1
        elif ch == closer:
            depth -= 1
            if depth == 0:
                return i
        elif ch in ('"', "'", '`'):
            quote = ch
            i += 1
            while i < len(text) and text[i] != quote:
                if text[i] == '\\':
                    i += 1
                i += 1
        i += 1
    return -1


def replace_js_object(html, var_name, token, decl_type='const'):
    """Replace a JS object/array assignment with a token placeholder."""
    patterns = [
        rf'(const\s+{var_name}\s*=\s*)',
        rf'(let\s+{var_name}\s*=\s*)',
        rf'(var\s+{var_name}\s*=\s*)',
    ]
    for pat in patterns:
        m = re.search(pat, html)
        if m:
            obj_start = m.end()
            if html[obj_start] in '{[':
                opener = html[obj_start]
                closer = '}' if opener == '{' else ']'
                obj_end = find_balanced_end(html, obj_start, opener, closer)
                if obj_end > 0:
                    # Also consume trailing semicolon
                    end = obj_end + 1
                    if end < len(html) and html[end] == ';':
                        end += 1
                    prefix = f'{decl_type} {var_name}='
                    html = html[:m.start()] + prefix + token + ';' + html[end:]
                    return html
    return html


def create_template():
    source = read_file(os.path.join(WORKSPACE, 'dashboard/index.html.bak'))
    html = source
    
    # ===== 1. TITLE =====
    html = html.replace(
        '<title>MOVEMENTMonitor — Norm Change Readiness Score</title>',
        '<title>{{SITE_TITLE}}</title>'
    )
    
    # ===== 2. CSS ROOT VARIABLES =====
    html = html.replace(
        '--accent: #00d4aa;',
        '--accent: {{ACCENT_COLOR}};'
    )
    html = html.replace(
        '--success: #00d4aa;',
        '--success: {{SUCCESS_COLOR}};'
    )
    html = html.replace(
        '--warning: #ffd93d;',
        '--warning: {{WARNING_COLOR}};'
    )
    html = html.replace(
        '--danger: #ff6b6b;',
        '--danger: {{DANGER_COLOR}};'
    )
    
    # ===== 3. GRADIENT COLORS (accent secondary) =====
    # Nav logo gradient
    html = html.replace(
        'linear-gradient(135deg, var(--accent), #00f5c4)',
        'linear-gradient(135deg, var(--accent), {{ACCENT_SECONDARY}})'
    )
    
    # ===== 4. NAV BAR =====
    # Replace the nav logo
    html = html.replace(
        'title="About MOVEMENTMonitor">MOVEMENT<span>Monitor</span>',
        'title="About {{SITE_NAME}}{{SITE_SUBTITLE}}">{{SITE_NAME}}<span>{{SITE_SUBTITLE}}</span>'
    )
    
    # Replace nav tabs
    nav_tabs_start = html.find('  <button class="nav-tab" data-tab="upcoming">')
    if nav_tabs_start > 0:
        # Find end of nav tabs (before nav-right)
        nav_tabs_end = html.find('  <div class="nav-right">', nav_tabs_start)
        if nav_tabs_end > 0:
            html = html[:nav_tabs_start] + '{{NAV_TABS}}\n' + html[nav_tabs_end:]
    
    # Replace updated date
    html = html.replace(
        'Updated: Mar 16, 2026',
        'Updated: {{UPDATED_DATE}}'
    )
    
    # ===== 5. FILTER OPTIONS =====
    # Replace filter-status options
    m = re.search(r'(<select id="filter-status">)(.*?)(</select>)', html, re.DOTALL)
    if m:
        html = html[:m.start(2)] + '\n    {{FILTER_STATUS_OPTIONS}}\n    ' + html[m.end(2):]
    
    # Replace filter-tag options
    m = re.search(r'(<select id="filter-tag">)(.*?)(</select>)', html, re.DOTALL)
    if m:
        html = html[:m.start(2)] + '\n    {{FILTER_TAG_OPTIONS}}\n    ' + html[m.end(2):]
    
    # Add category filter placeholder (movement doesn't have it)
    # Insert after filter-tag select
    filter_tag_end = html.find('</select>', html.find('id="filter-tag"'))
    if filter_tag_end > 0:
        insert_pos = filter_tag_end + len('</select>')
        html = html[:insert_pos] + '\n    {{CATEGORY_FILTERS}}' + html[insert_pos:]
    
    # ===== 6. SORT BUTTONS =====
    m = re.search(r'(<div class="filters" style="margin-bottom:8px;">)(.*?)(</div>)', html, re.DOTALL)
    if m:
        html = html[:m.start(2)] + '\n    {{SORT_BUTTONS}}\n  ' + html[m.end(2):]
    
    # ===== 7. ABOUT PAGE =====
    about_start_marker = '<div class="page active" id="page-about">'
    if about_start_marker not in html:
        about_start_marker = '<div class="page" id="page-about">'
    
    about_s = html.find(about_start_marker)
    if about_s > 0:
        content_start = about_s + len(about_start_marker)
        # Find the closing </div> by depth
        depth = 1
        i = content_start
        while i < len(html) and depth > 0:
            if html[i:i+5] == '<div ' or html[i:i+4] == '<div>':
                depth += 1
                i += 4
            elif html[i:i+6] == '</div>':
                depth -= 1
                if depth == 0:
                    break
                i += 6
            else:
                i += 1
        
        html = html[:content_start] + '\n{{ABOUT_CONTENT}}\n' + html[i:]
    
    # ===== 8. UPCOMING PAGE HEADER =====
    upcoming_start = '<div class="page" id="page-upcoming">'
    us = html.find(upcoming_start)
    if us > 0:
        header_start = us + len(upcoming_start)
        # Find the first section after the header card
        section2 = html.find('<!-- SECTION 2', header_start)
        if section2 == -1:
            section2 = html.find('🔬 Emerging Trends', header_start)
            if section2 > 0:
                # Go back to the div start
                section2 = html.rfind('<div ', header_start, section2)
        
        if section2 > 0:
            html = html[:header_start] + '\n  {{UPCOMING_HEADER}}\n\n  ' + html[section2:]
    
    # ===== 9. ECO FILTER TAGS =====
    eco_start = html.find('<div class="eco-filters">')
    if eco_start > 0:
        eco_inner_start = eco_start + len('<div class="eco-filters">')
        eco_end = html.find('</div>', eco_inner_start)
        if eco_end > 0:
            html = html[:eco_inner_start] + '''
    <input type="search" id="eco-search" class="eco-search" placeholder="Search organizations, funders...">
    <button class="eco-filter-tag active" data-eco-filter="all">All</button>
    {{ECO_FILTER_TAGS}}
  ''' + html[eco_end:]
    
    # ===== 10. FOOTER =====
    m = re.search(r'(<footer class="footer">)(.*?)(</footer>)', html, re.DOTALL)
    if m:
        html = html[:m.start(2)] + '\n  {{FOOTER_CONTENT}}\n' + html[m.end(2):]
    
    # ===== 11. JS DATA OBJECTS =====
    html = replace_js_object(html, 'MOVEMENT_LANGUAGE', '{{MOVEMENT_LANGUAGE}}', 'const')
    html = replace_js_object(html, 'INTERVENTION_WINDOWS', '{{INTERVENTION_WINDOWS}}', 'const')
    html = replace_js_object(html, 'INLINE_CASES_2026', '{{INLINE_CASES}}', 'const')
    html = replace_js_object(html, 'CANDIDATES', '{{CANDIDATES}}', 'const')
    html = replace_js_object(html, 'PRIORITY_MOVEMENTS', '{{PRIORITY_MOVEMENTS}}', 'const')
    html = replace_js_object(html, 'KEY_ACTORS', '{{KEY_ACTORS}}', 'const')
    html = replace_js_object(html, 'HISTORICAL_PATTERNS', '{{HISTORICAL_PATTERNS}}', 'const')
    html = replace_js_object(html, 'DEPLOY_BADGE_CONFIG', '{{DEPLOY_BADGE_CONFIG}}', 'const')
    html = replace_js_object(html, 'TRAJECTORY_CONFIG', '{{TRAJECTORY_CONFIG}}', 'const')
    html = replace_js_object(html, 'ECOSYSTEM_FALLBACK', '{{ECOSYSTEM_FALLBACK}}', 'const')
    html = replace_js_object(html, 'FORECAST_EVENTS', '{{FORECAST_EVENTS}}', 'const')
    html = replace_js_object(html, 'FORECAST_FALLBACK_DATA', '{{FORECAST_FALLBACK_DATA}}', 'const')
    html = replace_js_object(html, 'STILL_ACTIVE_IDS', '{{STILL_ACTIVE_IDS}}', 'const')
    
    # ===== 12. EXTRA CSS =====
    # Add extra CSS injection point before </style>
    style_end = html.find('</style>')
    if style_end > 0:
        html = html[:style_end] + '\n{{EXTRA_CSS}}\n' + html[style_end:]
    
    # ===== 13. EXTRA JS =====
    # Add extra JS after the helper functions section, before renderStats
    # Find a good insertion point
    render_stats = html.find('function renderStats()')
    if render_stats > 0:
        html = html[:render_stats] + '{{EXTRA_JS}}\n\n' + html[render_stats:]
    
    # ===== 14. RESEARCH MODAL =====
    # Replace research modal HTML
    research_html_start = html.find('<div class="research-modal-overlay"')
    if research_html_start > 0:
        # Find end of the research modal div (2 levels)
        research_html_end = html.find('</div>\n</div>', research_html_start)
        if research_html_end > 0:
            research_html_end += len('</div>\n</div>')
            html = html[:research_html_start] + '{{RESEARCH_MODAL_HTML}}' + html[research_html_end:]
    
    # Replace research modal JS
    research_js_start = html.find('// ===== RESEARCH REQUEST FUNCTIONALITY =====')
    if research_js_start > 0:
        research_js_end = html.find('</script>', research_js_start)
        if research_js_end > 0:
            html = html[:research_js_start] + '{{RESEARCH_MODAL_JS}}\n' + html[research_js_end:]
    
    # Replace report modal JS  
    report_js_start = html.find('// ===== REPORT FORM FUNCTIONALITY =====')
    if report_js_start > 0:
        report_js_end = html.find('</script>', report_js_start)
        if report_js_end > 0:
            html = html[:report_js_start] + '{{REPORT_MODAL_JS}}\n' + html[report_js_end:]
    
    # ===== 15. REPORT SUBTITLE =====
    html = html.replace(
        "Help us keep the data accurate. Paste a link, share a fact, or describe what's wrong.",
        "{{REPORT_SUBTITLE}}"
    )
    
    # Write template
    template_path = os.path.join(SCRIPT_DIR, 'template.html')
    write_file(template_path, html)
    
    # Count remaining hardcoded movement references
    movement_refs = len(re.findall(r'movement', html, re.IGNORECASE))
    print(f"Note: {movement_refs} case-insensitive 'movement' references remain in template")
    print("(Most are generic terms like 'movement-link', 'cross-movement' etc. which are shared)")


if __name__ == '__main__':
    create_template()
