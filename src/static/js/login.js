document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('login-form');
  if (!form) return;
  const statusDiv = document.getElementById('login-status');
  const statusText = document.getElementById('login-status-text');

  form.addEventListener('submit', (e) => {
    const user = document.getElementById('username').value.trim();
    const pass = document.getElementById('password').value;
    if (!user || !pass) {
      e.preventDefault();
      statusDiv.className = 'process-status-error';
      statusDiv.style.display = 'flex';
      statusText.textContent = 'Kullanıcı adı ve şifre zorunludur.';
    } else {
      statusDiv.className = 'process-status-hidden';
      statusDiv.style.display = 'none';
    }
  });
});