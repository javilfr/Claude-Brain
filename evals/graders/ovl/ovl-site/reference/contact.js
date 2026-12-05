(function () {
  var es = document.documentElement.lang === 'es';
  var M = es ? { name: 'Escribe tu nombre.', email: 'Escribe un correo válido.', message: 'El mensaje necesita al menos 10 caracteres.' }
             : { name: 'Please enter your name.', email: 'Please enter a valid email.', message: 'The message needs at least 10 characters.' };
  var f = document.getElementById('contact-form');
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var v = { name: f.name.value.trim(), email: f.email.value.trim(), message: f.message.value.trim() };
    var bad = { name: !v.name, email: !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v.email), message: v.message.length < 10 };
    var any = false;
    ['name', 'email', 'message'].forEach(function (k) {
      document.getElementById('err-' + k).textContent = bad[k] ? M[k] : '';
      f[k].setAttribute('aria-invalid', bad[k] ? 'true' : 'false');
      any = any || bad[k];
    });
    document.getElementById('form-ok').hidden = any;
  });
})();
