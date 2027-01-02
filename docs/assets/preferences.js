// Restore the palette before loading the stylesheet. The default does not follow the OS.
try {
  if (localStorage.getItem('hermes-lab.journal.theme') === 'light') {
    document.documentElement.dataset.theme = 'light';
  }
} catch { /* Reading does not require storage. */ }

// The original guide used the home page for its overview. Keep its bookmarks.
function oldOverview() {
  let id;
  try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
  if (!id) return;
  const link = document.getElementById(id);
  if (link?.matches('.legacy a')) location.replace(link.href);
}
document.addEventListener('DOMContentLoaded', oldOverview);
window.addEventListener('hashchange', oldOverview);
