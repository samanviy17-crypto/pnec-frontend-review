document.addEventListener('DOMContentLoaded', () => {
  const token = new URLSearchParams(location.search).get('token');
  history.replaceState(null, '', location.pathname);
  const form = document.getElementById('reset-form');
  const error = document.getElementById('reset-error');
  if (!token) { window.PNECLocale.text(error, 'Request a new password reset link.'); form.hidden = true; return; }
  form.addEventListener('submit', async event => {
    event.preventDefault(); error.textContent = '';
    const password = document.getElementById('reset-password').value;
    if (password !== document.getElementById('reset-confirm').value) { window.PNECLocale.text(error, 'Passwords do not match.'); return; }
    const button = form.querySelector('button'); button.disabled = true;
    try {
      await resetPassword(token, password);
      localStorage.removeItem('pnec_token'); sessionStorage.removeItem('pnec_token'); localStorage.removeItem('pnec_user'); sessionStorage.removeItem('pnec_user');
      window.PNECLocale.text(document.getElementById('reset-success'), 'Password updated. Sign in with your new password.'); form.hidden = true;
    } catch (failure) { window.PNECLocale.text(error, requestErrorKey(failure)); }
    finally { button.disabled = false; }
  });
});
