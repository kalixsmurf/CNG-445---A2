document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('societies-form');
  const statusDiv = document.getElementById('societies-status');
  const statusText = document.getElementById('societies-status-text');
  if (!form) return;
  form.addEventListener('submit', (e) => {
    const name = document.getElementById('name').value.trim();
    if (!name) {
      e.preventDefault();
      statusDiv.className = 'process-status-error';
      statusDiv.style.display = 'flex';
      statusText.textContent = 'Society name is required.';
    } else {
      statusDiv.className = 'process-status-hidden';
      statusDiv.style.display = 'none';
    }
  });
});