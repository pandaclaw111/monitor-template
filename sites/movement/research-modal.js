// ===== RESEARCH REQUEST FUNCTIONALITY =====
(function() {
  let researchCaseId = null;
  let researchCaseName = null;
  let researchPriority = 'normal';

  window.openResearchRequestModal = function(caseId, caseName, mode) {
    researchCaseId = caseId;
    researchCaseName = caseName;
    researchPriority = 'normal';

    document.getElementById('research-case-name').textContent = caseName;
    document.getElementById('research-case-id').textContent = '#' + caseId;
    document.getElementById('research-description').value = '';
    document.getElementById('research-status').className = 'research-status';
    document.getElementById('research-status').style.display = 'none';
    document.getElementById('research-submit-btn').disabled = false;
    document.getElementById('research-submit-btn').textContent = 'Submit Request';

    // Reset priority pills
    document.querySelectorAll('.research-priority-pill').forEach(p => p.classList.remove('active'));
    document.querySelector('.research-priority-pill[data-priority="normal"]').classList.add('active');

    if (mode === 'bug') {
      document.getElementById('research-modal-title').textContent = '🐛 Report Issue';
      document.getElementById('research-type').value = 'Bug/error report';
      document.getElementById('research-description').placeholder = 'What\'s wrong? Describe the factual error, broken link, or outdated information...';
    } else {
      document.getElementById('research-modal-title').textContent = '📚 Request Additional Research';
      document.getElementById('research-type').value = 'Deep research';
      document.getElementById('research-description').placeholder = 'What specifically needs research? Be as detailed as possible...';
    }

    document.getElementById('research-modal-overlay').classList.add('open');
    document.getElementById('research-description').focus();
  };

  window.closeResearchModal = function() {
    document.getElementById('research-modal-overlay').classList.remove('open');
  };

  window.setResearchPriority = function(el) {
    document.querySelectorAll('.research-priority-pill').forEach(p => p.classList.remove('active'));
    el.classList.add('active');
    researchPriority = el.dataset.priority;
  };

  window.submitResearchRequest = async function() {
    const description = document.getElementById('research-description').value.trim();
    const type = document.getElementById('research-type').value;
    const statusEl = document.getElementById('research-status');
    const submitBtn = document.getElementById('research-submit-btn');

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
          caseId: researchCaseId,
          caseName: researchCaseName,
          type: type,
          description: description,
          priority: researchPriority
        })
      });

      if (response.ok || response.status === 201) {
        statusEl.textContent = '✓ Request submitted! We\'ll review and prioritize.';
        statusEl.className = 'research-status success';
        submitBtn.textContent = 'Submitted!';
        setTimeout(() => closeResearchModal(), 2000);
      } else if (response.status === 429) {
        statusEl.textContent = 'Too many requests. Please wait a moment.';
        statusEl.className = 'research-status error';
        submitBtn.disabled = false;
        submitBtn.textContent = 'Submit Request';
      } else {
        throw new Error('Server error');
      }
    } catch (err) {
      statusEl.textContent = 'Something went wrong. Try again.';
      statusEl.className = 'research-status error';
      submitBtn.disabled = false;
      submitBtn.textContent = 'Submit Request';
    }
  };

  // Close on overlay click
  document.getElementById('research-modal-overlay').addEventListener('click', function(e) {
    if (e.target === this) closeResearchModal();
  });

  // Close on Escape
  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && document.getElementById('research-modal-overlay').classList.contains('open')) {
      closeResearchModal();
    }
  });
})();