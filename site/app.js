const one = selector => document.querySelector(selector);
const all = selector => document.querySelectorAll(selector);
const theme = one('#theme');
function setTheme(light) {
  document.documentElement.classList.toggle('light', light);
  theme.setAttribute('aria-pressed', String(light));
}
try { setTheme(localStorage.getItem('hdl-labkit-theme') === 'light'); } catch {}
theme.onclick = () => {
  const light = !document.documentElement.classList.contains('light');
  setTheme(light);
  try { localStorage.setItem('hdl-labkit-theme', light ? 'light' : 'dark'); } catch {}
};

const menu = one('#menu');
function toggleMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  one('#nav').classList.toggle('open', open);
}
menu.onclick = () => toggleMenu(!one('#nav').classList.contains('open'));
one('#nav').onclick = () => toggleMenu(false);
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && one('#nav').classList.contains('open')) {
    toggleMenu(false);
    menu.focus();
  }
});
function updateLanguageLink() { one('#lang').hash = location.hash; }
updateLanguageLink();
window.addEventListener('hashchange', updateLanguageLink);

function select(key, callback) {
  const buttons = all('[data-' + key + ']');
  for (const button of buttons) {
    button.onclick = () => {
      for (const other of buttons) other.setAttribute('aria-pressed', String(other === button));
      callback(button.dataset[key]);
    };
  }
  buttons[0].click();
}
select('filter', value => {
  for (const lab of all('.lab')) lab.hidden = value !== 'all' && lab.dataset.group !== value;
});
select('os', value => {
  one('#win').hidden = value !== 'win';
  one('#linux').hidden = value !== 'linux';
});
const dialog = one('dialog');
for (const link of all('[data-lab]')) {
  link.onclick = event => {
    if (!dialog.showModal || event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    const lab = link.closest('article');
    const name = lab.querySelector('h3').textContent;
    one('#wave-title').textContent = name;
    one('#wave').alt = name + ' · VCD';
    one('#wave').src = link.href;
    one('#wave-link').href = link.href;
    one('#tutorial').href = lab.querySelector('.out').href;
    dialog.showModal();
  };
}
document.documentElement.classList.add('js');
