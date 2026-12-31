// The phone's line to the Night: one WebSocket that puts itself back
// together after a locked screen, a dead spot or a reload.
// See docs/one-screen/CONTRACT.md, section 3.

const FINAL = new Set([4001, 4002, 4003, 4004, 4005]);
const TOO_FAST = 4008;

export class Link {
  /** `on` gets: open(), message(m), away(), closed(code). */
  constructor(url, on) {
    this.url = url;
    this.on = on;
    this.tries = 0;
    this.done = false;
    this.wake = () => { if (document.visibilityState === 'visible') this.check(); };
    document.addEventListener('visibilitychange', this.wake);
    addEventListener('online', this.wake);
    addEventListener('pageshow', this.wake);
    this.beat = setInterval(() => { if (document.visibilityState === 'visible') this.check(); }, 25_000);
    this.connect();
  }

  connect() {
    if (this.done) return;
    clearTimeout(this.timer);
    clearTimeout(this.pong);
    const socket = new WebSocket(this.url);
    this.socket = socket;
    const current = () => this.socket === socket && !this.done;
    socket.onopen = () => {
      if (current()) this.on.open();
    };
    socket.onmessage = (event) => {
      if (!current()) return;
      clearTimeout(this.pong);
      if (event.data === 'pong') return;
      let message;
      try { message = JSON.parse(event.data); } catch { return; }
      if (message?.t === 'relay' && message.status === 'closed') this.lost(message.code);
      else if (message?.t) {
        this.tries = 0;
        this.on.message(message);
      }
    };
    socket.onclose = (event) => { if (current()) this.lost(event.code); };
  }

  lost(code) {
    const old = this.socket;
    this.socket = null;
    try { old?.close(); } catch { /* already closed */ }
    clearTimeout(this.pong);
    if (FINAL.has(code)) {
      this.stop();
      this.on.closed(code);
      return;
    }
    this.on.away(code === TOO_FAST);
    this.tries += 1;
    const wait = Math.min(8, 2 ** (this.tries - 1)) * 1000;
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.connect(), code === TOO_FAST ? Math.max(wait, 3000) : wait);
  }

  /** Is the line really alive? A phone that slept often thinks so wrongly. */
  check() {
    if (this.done) return;
    if (!this.socket || this.socket.readyState > 1) return this.connect();
    if (this.socket.readyState !== 1) return;
    this.socket.send('ping');
    clearTimeout(this.pong);
    this.pong = setTimeout(() => this.lost(0), 4000);
  }

  send(message) {
    if (this.socket?.readyState !== 1) return false;
    this.socket.send(JSON.stringify(message));
    return true;
  }

  stop() {
    this.done = true;
    clearInterval(this.beat);
    clearTimeout(this.timer);
    clearTimeout(this.pong);
    document.removeEventListener('visibilitychange', this.wake);
    removeEventListener('online', this.wake);
    removeEventListener('pageshow', this.wake);
    try { this.socket?.close(); } catch { /* already closed */ }
  }
}
