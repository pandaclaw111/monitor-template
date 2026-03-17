function getStatusForCase(c) {
  if (c.failed) return 'failed';
  const enriched = ENRICHED_DATA && ENRICHED_DATA[String(c.id)];
  const outcomeScore = enriched ? enriched.outcome_score : null;
  const markers = enriched ? (enriched.progress_markers || []) : [];
  const lastType = markers.length ? markers[markers.length-1].type : null;
  if (outcomeScore === 5) return 'norm-changed';
  if (lastType === 'REVERSAL') return 'under-threat';
  if (lastType === 'ONGOING' || outcomeScore >= 3) return 'ongoing';
  if (outcomeScore >= 2) return 'partial';
  return 'resolved';
}