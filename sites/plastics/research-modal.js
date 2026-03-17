// ===== RESEARCH REQUEST FUNCTIONALITY =====
(function() {
  const overlay = document.getElementById('research-modal-overlay');
  const closeBtn = document.getElementById('research-modal-close');
  const titleEl = document.getElementById('research-modal-title');
  const caseNameEl = document.getElementById('research-case-name');
  const caseIdDisplay = document.getElementById('research-case-id-display');
  const typeSelect = document.getElementById('research-type');
  const descEl = document.getElementById('research-description');
  const submitBtn = document.getElementById('research-submit-btn');
  const statusEl = document.getElementById('research-status');
  const priorityNormal = document.getElementById('priority-normal');
  const priorityUrgent = document.getElementById('priority-urgent');

  let currentCaseId = null;
  let currentCaseName = null;
  let currentPriority = 'normal';

  function openResearchRequestModal(caseId, caseName, mode) {
    currentCaseId = caseId;
    currentCaseName = caseName;
    currentPriority = 'normal';

    caseNameEl.textContent = caseName;
    caseIdDisplay.textContent = `(ID: ${caseId})`;

    if (mode === 'bug') {
      titleEl.textContent = '🐛 Report Issue';
      typeSelect.value = 'bug_error_report';
      descEl.placeholder = 'Describe the issue: factual errors, broken links, outdated information...';
    } else {
      titleEl.textContent = '📚 Request Additional Research';
      typeSelect.value = 'deep_research';
      descEl.placeholder = 'What specifically would you like researched? Any particular questions, missing data, or errors you\'ve noticed...';
    }

    // Reset form
    descEl.value = '';
    statusEl.className = 'research-status';
    statusEl.style.display = 'none';
    submitBtn.disabled = false;
    submitBtn.textContent = 'Submit Request';
    priorityNormal.classList.add('active');
    priorityUrgent.classList.remove('active');

    overlay.classList.add('open');
    document.body.style.overflow = 'hidden';
    descEl.focus();
  }

  function closeResearchModal() {
    overlay.classList.remove('open');
    const caseModal = document.getElementById('modal-overlay');
    if (!caseModal || !caseModal.classList.contains('open')) {
      document.body.style.overflow = '';
    }
  }

  // Priority toggles
  priorityNormal.addEventListener('click', () => {
    currentPriority = 'normal';
    priorityNormal.classList.add('active');
    priorityUrgent.classList.remove('active');
  });
  priorityUrgent.addEventListener('click', () => {
    currentPriority = 'urgent';
    priorityUrgent.classList.add('active');
    priorityNormal.classList.remove('active');
  });

  closeBtn.addEventListener('click', closeResearchModal);
  overlay.addEventListener('click', (e) => {
    if (e.target === overlay) closeResearchModal();
  });

  submitBtn.addEventListener('click', async () => {
    const description = descEl.value.trim();
    if (!description) {
      statusEl.textContent = 'Please enter a description.';
      statusEl.className = 'research-status error';
      return;
    }

    submitBtn.disabled = true;
    submitBtn.textContent = 'Submitting...';
    statusEl.style.display = 'none';

    try {
      const response = await fetch('/api/requests', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          caseId: currentCaseId,
          caseName: currentCaseName,
          type: typeSelect.value,
          description: description,
          priority: currentPriority
        })
      });

      if (response.ok) {
        statusEl.textContent = '✓ Request submitted! Our research team will review it.';
        statusEl.className = 'research-status success';
        submitBtn.textContent = 'Submitted!';
        setTimeout(() => closeResearchModal(), 2500);
      } else {
        const data = await response.json();
        throw new Error(data.error || 'Server error');
      }
    } catch (err) {
      statusEl.textContent = err.message || 'Something went wrong. Try again.';
      statusEl.className = 'research-status error';
      submitBtn.disabled = false;
      submitBtn.textContent = 'Submit Request';
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && overlay.classList.contains('open')) {
      closeResearchModal();
    }
  });

  window.openResearchRequestModal = openResearchRequestModal;
})();