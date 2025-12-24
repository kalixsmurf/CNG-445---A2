document.addEventListener('DOMContentLoaded', () => {
  // Optional: basic client-side guidance for search
  const forms = document.querySelectorAll('form');
  forms.forEach(f => {
    if (f.action.endsWith('/search')) {
      f.addEventListener('submit', () => {
        // Allow empty keywords; backend handles matching and grouping
        // Could add hints or trimming here if needed
        const kw = document.getElementById('keywords');
        if (kw) kw.value = kw.value.trim();
      });
    }
  });
});