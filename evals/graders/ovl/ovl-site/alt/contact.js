document.addEventListener('DOMContentLoaded', () => {
  const spanish = document.documentElement.getAttribute('lang') === 'es';
  const text = spanish
    ? ['Falta el nombre.', 'El correo no es válido.', 'Escribe al menos 10 caracteres.']
    : ['Name is required.', 'Email is not valid.', 'At least 10 characters please.'];
  const form = document.getElementById('contact-form');
  form.onsubmit = (ev) => {
    ev.preventDefault();
    const els = form.elements;
    const ok = [els.name.value.trim().length > 0, /^\S+@\S+\.\S+$/.test(els.email.value.trim()), els.message.value.trim().length >= 10];
    ['name', 'email', 'message'].forEach((k, i) => {
      document.getElementById('err-' + k).innerText = ok[i] ? '' : text[i];
      els[k].setAttribute('aria-invalid', String(!ok[i]));
    });
    document.getElementById('form-ok').style.display = ok.every(Boolean) ? 'block' : 'none';
  };
});
