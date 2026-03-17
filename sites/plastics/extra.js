function getCategoryForCase(c) {
  const tags = c.tags || [];
  const name = (c.name || '').toLowerCase();
  const issue = (c.issue || '').toLowerCase();
  const text = name + ' ' + issue + ' ' + tags.join(' ');
  if (tags.includes('epr') || tags.includes('EPR') || tags.includes('producer-responsibility') || text.includes('epr') || text.includes('producer responsibility')) return 'epr';
  if (tags.includes('pfas') || tags.includes('PFAS') || text.includes('pfas') || text.includes('forever chemical')) return 'pfas';
  if (tags.includes('microplastics') || tags.includes('microbeads') || tags.includes('nanoplastics') || text.includes('microplastic') || text.includes('health')) return 'microplastics-health';
  if (tags.includes('treaty') || tags.includes('INC') || tags.includes('un') || text.includes('treaty') || text.includes('inc-') || text.includes('international')) return 'treaty-international';
  if (tags.includes('ocean') || tags.includes('ocean-plastics') || tags.includes('ghost-gear') || tags.includes('marine-life') || text.includes('ocean') || text.includes('marine')) return 'ocean-marine';
  if (tags.includes('bag-ban') || tags.includes('ban') || tags.includes('foam-ban') || tags.includes('plastic-bag-ban') || tags.includes('single-use') || text.includes(' ban')) return 'bans';
  if (tags.includes('chemical-recycling') || tags.includes('false-solution') || tags.includes('false-solutions') || tags.includes('pyrolysis') || text.includes('chemical recycling')) return 'chemical-recycling';
  if (tags.includes('deposit-return') || tags.includes('bottle-bill') || tags.includes('DRS') || text.includes('deposit') || text.includes('bottle bill')) return 'deposit-return';
  if (tags.includes('recycling') || tags.includes('recycling-infrastructure') || tags.includes('infrastructure') || text.includes('recycling')) return 'recycling-infrastructure';
  if (tags.includes('industry') || tags.includes('lobbying') || tags.includes('opposition') || tags.includes('preemption') || tags.includes('greenwashing') || text.includes('industry') || text.includes('lobby')) return 'industry-opposition';
  return '';
}

function getRegionGroupEnhanced(r) {
  const x = (r || '').toLowerCase();
  if (x === 'united states (federal)' || x === 'us') return 'US Federal';
  // US states
  const usStates = ['california','colorado','hawaii','illinois','maine','maryland','massachusetts','minnesota','new jersey','new york','oregon','rhode island','washington'];
  if (usStates.some(s => x === s)) return 'US States';
  // International
  if (['eu','uk','global','rwanda','kenya','south africa','india','china','japan','south korea','australia','chile','colombia'].some(s => x.includes(s))) return 'International';
  // Canada
  if (x.includes('canada') || x.includes('british columbia') || x.includes('ontario') || x.includes('quebec')) return 'International';
  return 'International';
}

function updateActiveFilterCount() {
  let count = 0;
  if (document.getElementById('search-input').value) count++;
  if (document.getElementById('filter-region').value) count++;
  if (document.getElementById('filter-status').value) count++;
  if (document.getElementById('filter-category').value) count++;
  if (document.getElementById('filter-tag').value) count++;
  if (parseInt(document.getElementById('filter-score').value) > 0) count++;
  const badge = document.getElementById('active-filter-count');
  if (count > 0) {
    badge.textContent = count;
    badge.style.display = 'inline';
  } else {
    badge.style.display = 'none';
  }
}

function getStatusForCase(c) {
  if (c.failed) return 'failed';
  const tags = c.tags || [];
  // Check tags for explicit status indicators
  if (tags.includes('legal-challenge')) return 'legal-challenge';
  if (tags.includes('delayed')) return 'delayed';
  if (tags.includes('stalemate') || tags.includes('blocking')) return 'stalled';
  if (tags.includes('proposed') || tags.includes('pending')) return 'proposed';
  if (tags.includes('passed')) return 'passed';
  if (tags.includes('active')) return 'active';
  // Infer from enriched data
  const enriched = ENRICHED_DATA && ENRICHED_DATA[String(c.id)];
  const outcomeScore = enriched ? enriched.outcome_score : null;
  const markers = enriched ? (enriched.progress_markers || []) : [];
  const lastType = markers.length ? markers[markers.length-1].type : null;
  if (outcomeScore === 5) return 'implemented';
  if (lastType === 'REVERSAL') return 'stalled';
  if (lastType === 'ONGOING' || outcomeScore >= 3) return 'active';
  if (outcomeScore >= 2) return 'passed';
  if (outcomeScore === 1) return 'proposed';
  return 'active';
}