function isValidPassword(p) {
  if (!p || p.length < 10) return false;
  return /[A-Z]/.test(p) && /[a-z]/.test(p) && /\d/.test(p);
}

document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('profile-form');
  const statusDiv = document.getElementById('profile-status');
  const statusText = document.getElementById('profile-status-text');
  if (!form) return;
  form.addEventListener('submit', (e) => {
    const fullname = document.getElementById('fullname').value.trim();
    const email = document.getElementById('email').value.trim();
    const pw = document.getElementById('password').value;

    const showError = (msg) => {
      statusDiv.className = 'process-status-error';
      statusDiv.style.display = 'flex';
      statusText.textContent = msg;
    };

    statusDiv.className = 'process-status-hidden';
    statusDiv.style.display = 'none';

    if (!fullname) { e.preventDefault(); showError('Full name is required.'); return; }
    if (!email) { e.preventDefault(); showError('Email is required.'); return; }
    if (pw && !isValidPassword(pw)) {
      e.preventDefault();
      showError('Password must be ≥10 chars with upper, lower, digit.');
      return;
    }
  });
});