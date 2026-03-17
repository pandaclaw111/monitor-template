// ===== REPORT FORM FUNCTIONALITY =====
(function() {
  const fab = document.getElementById('report-fab');
  const overlay = document.getElementById('report-modal-overlay');
  const closeBtn = document.getElementById('report-modal-close');
  const pills = document.getElementById('report-type-pills');
  const submitBtn = document.getElementById('report-submit-btn');
  const statusEl = document.getElementById('report-status');
  const contextEl = document.getElementById('report-context');
  const caseNameEl = document.getElementById('report-case-name');
  const messageEl = document.getElementById('report-message');
  const urlEl = document.getElementById('report-url');
  
  let selectedType = 'wrong_source';
  let reportCaseId = null;
  let reportCaseName = null;
  
  function openReportModal() {
    // Check if a case modal is open to get context
    const caseModal = document.getElementById('modal-overlay');
    if (caseModal && caseModal.classList.contains('open') && typeof currentModalId !== 'undefined' && currentModalId !== null) {
      const caseData = ALL_CASES.find(c => c.id === currentModalId);
      if (caseData) {
        reportCaseId = caseData.id;
        reportCaseName = caseData.name;
        caseNameEl.textContent = caseData.name;
        contextEl.style.display = 'block';
      }
    } else {
      reportCaseId = null;
      reportCaseName = null;
      contextEl.style.display = 'none';
    }
    
    // Reset form
    messageEl.value = '';
    urlEl.value = '';
    statusEl.className = 'report-status';
    statusEl.style.display = 'none';
    submitBtn.disabled = false;
    submitBtn.textContent = 'Submit Report';
    
    // Reset pills
    document.querySelectorAll('.report-type-pill').forEach(p => p.classList.remove('active'));
    document.querySelector('.report-type-pill[data-type="wrong_source"]').classList.add('active');
    selectedType = 'wrong_source';
    
    overlay.classList.add('open');
    document.body.style.overflow = 'hidden';
    messageEl.focus();
  }
  
  function closeReportModal() {
    overlay.classList.remove('open');
    // Don't restore body overflow if case modal is still open
    const caseModal = document.getElementById('modal-overlay');
    if (!caseModal || !caseModal.classList.contains('open')) {
      document.body.style.overflow = '';
    }
  }
  
  fab.addEventListener('click', openReportModal);
  
  closeBtn.addEventListener('click', closeReportModal);
  
  overlay.addEventListener('click', (e) => {
    if (e.target === overlay) closeReportModal();
  });
  
  // Handle pill selection
  pills.addEventListener('click', (e) => {
    const pill = e.target.closest('.report-type-pill');
    if (pill) {
      document.querySelectorAll('.report-type-pill').forEach(p => p.classList.remove('active'));
      pill.classList.add('active');
      selectedType = pill.dataset.type;
    }
  });
  
  // Handle form submission
  submitBtn.addEventListener('click', async () => {
    const message = messageEl.value.trim();
    
    if (!message) {
      statusEl.textContent = 'Please enter a message.';
      statusEl.className = 'report-status error';
      return;
    }
    
    submitBtn.disabled = true;
    submitBtn.textContent = 'Submitting...';
    statusEl.style.display = 'none';
    
    const payload = {
      reportType: selectedType,
      message: message
    };
    
    if (reportCaseId) payload.caseId = reportCaseId;
    if (reportCaseName) payload.caseName = reportCaseName;
    if (urlEl.value.trim()) payload.url = urlEl.value.trim();
    
    try {
      const response = await fetch('/submit-report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      
      if (response.ok) {
        statusEl.textContent = '✓ Report received. We\'ll review and update.';
        statusEl.className = 'report-status success';
        submitBtn.textContent = 'Submitted!';
        
        // Auto-close after success
        setTimeout(() => {
          closeReportModal();
        }, 2000);
      } else {
        throw new Error('Server error');
      }
    } catch (err) {
      statusEl.textContent = 'Something went wrong. Try again.';
      statusEl.className = 'report-status error';
      submitBtn.disabled = false;
      submitBtn.textContent = 'Submit Report';
    }
  });
  
  // Close on Escape
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && overlay.classList.contains('open')) {
      closeReportModal();
    }
  });
  
  // Expose to global scope for onclick handlers in HTML
  window.openReportModal = openReportModal;
})();