document.addEventListener('DOMContentLoaded', initForgotPage);

const SITE_BASE = window.PNEC_SITE_BASE || '';

function initForgotPage() {
  const form = document.getElementById('forgot-form');
  if (form) form.addEventListener('submit', handleForgotSubmit);
}

async function handleForgotSubmit(e) {
  e.preventDefault();
  const email = document.getElementById('forgot-email').value.trim();
  const errorBox = document.getElementById('forgot-error');
  const successBox = document.getElementById('forgot-success');
  const btn = document.getElementById('forgot-submit-btn');

  errorBox.textContent = '';
  successBox.style.display = 'none';

  if (!email) {
    errorBox.textContent = 'Please enter your email address.';
    return;
  }

  btn.disabled = true;
  btn.textContent = 'Sending…';

  try {
    await requestPasswordReset(email);
    window.PNECLocale.text(successBox, 'If that email is registered, a reset link has been sent.');
    successBox.style.display = 'block';
    document.getElementById('forgot-form').style.display = 'none';
  } catch (error) {
    window.PNECLocale.text(errorBox, requestErrorKey(error));
  } finally {
    btn.disabled = false;
    btn.textContent = 'Send Reset Link';
  }
}
