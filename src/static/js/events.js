document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('events-form');
  const feeRow = document.getElementById('fee_row');
  const statusDiv = document.getElementById('events-status');
  const statusText = document.getElementById('events-status-text');

  // Toggle fee field visibility
  document.querySelectorAll('input[name="fee_radio"]').forEach(r => {
    r.addEventListener('change', () => {
      feeRow.style.display = (r.value === 'paid' && r.checked) ? 'grid' : 'none';
    });
    if (r.value === 'paid' && r.checked) {
      feeRow.style.display = 'grid';
    }
  });

  if (!form) return;
  form.addEventListener('submit', (e) => {
    const name = document.getElementById('name').value.trim();
    const timeDate = document.getElementById('time_date').value.trim();
    const desc = document.getElementById('description').value.trim();
    const feeRadioPaid = document.querySelector('input[name="fee_radio"][value="paid"]')?.checked;
    const feeVal = document.getElementById('fee').value.trim();
    const selectedSocieties = Array.from(document.querySelectorAll('input[name="societies"]:checked'));

    statusDiv.className = 'process-status-hidden';
    statusDiv.style.display = 'none';

    if (!name) { e.preventDefault(); showError('Event name is required.'); return; }
    if (!timeDate) { e.preventDefault(); showError('Time & Date is required.'); return; }
    if (!desc) { e.preventDefault(); showError('Description is required.'); return; }
    if (!selectedSocieties.length) { e.preventDefault(); showError('Select at least one society.'); return; }
    if (feeRadioPaid) {
      if (!feeVal) { e.preventDefault(); showError('Fee is required for paid events.'); return; }
      if (isNaN(Number(feeVal))) { e.preventDefault(); showError('Fee must be a number.'); return; }
    }

    function showError(msg) {
      statusDiv.className = 'process-status-error';
      statusDiv.style.display = 'flex';
      statusText.textContent = msg;
    }
  });
});