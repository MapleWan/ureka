/* ===== Simple Hash Router ===== */
const Router = {
  routes: {},

  register(path, handler) {
    this.routes[path] = handler;
  },

  navigate(path) {
    window.location.hash = '#' + path;
  },

  _handle() {
    const hash = window.location.hash.slice(1) || 'notes';
    const [base, ...rest] = hash.split('/');
    const handler = this.routes[base] || this.routes['notes'];
    handler({ base, rest });
  },

  init() {
    window.addEventListener('hashchange', () => this._handle());
    this._handle();
  }
};
