/* ===== Simple State Management ===== */
const Store = {
  _state: {},
  _listeners: {},

  get(key) {
    return this._state[key];
  },

  set(key, value) {
    this._state[key] = value;
    (this._listeners[key] || []).forEach(fn => fn(value));
  },

  on(key, fn) {
    if (!this._listeners[key]) this._listeners[key] = [];
    this._listeners[key].push(fn);
  },

  init() {
    this.set('currentPage', 'notes');
    this.set('sidebarOpen', false);
    this.set('currentNoteId', null);
    this.set('currentChatSession', null);
    this.set('settingsTab', 'profile');
    this.set('searchQuery', '');
    this.set('discoverItems', generateDiscovery());
    this.set('noteFilter', 'all');
    this.set('noteSort', 'updated');
  }
};
