// The guest page. The host's app decides everything; this draws the newest
// view it sent and passes taps back. One job on the screen at a time.
// See docs/one-screen/CONTRACT.md, sections 4 to 6.

import { h, draw } from './dom.js?v=4c268d41';
import { Draft } from './draft.js?v=4c268d41';
import { Link } from './link.js?v=4c268d41';
import { RELAY } from './where.js?v=4c268d41';

const LETTERS = /[^BCDFGHJKLMNPQRSTVWXZ]/g;
const LONGEST_COUNTDOWN = 60_000;
const LOST = 'Your phone lost the Night for a second. Try again.';
const LONG_WAIT = 30_000;

const app = {
  screen: 'starting', // starting, code, join, night, over
  code: '',
  name: recall('mvn.name') ?? '',
  view: null,
  search: false,
  over: null, // { text, fresh, retry }
};

let link = null;
let mine = {}; // taps not answered yet, for the video that's playing
let picker = {}; // the pick screen: list, results, chosen, busy, wrong
let draft = null;
let scoring = null; // the video whose score pad is open while ranking
let revealAt = 0;
let toastTimer = 0;
let lastReact = 0;
let requests = 0;
const waiting = new Map();
const unsent = new Map(); // a score or a guess that's waiting for the line
const gone = new Set(); // pictures YouTube no longer has

// MARK: starting

async function start() {
  app.code = tidyCode(location.hash);
  fetch(`${RELAY}/api/config`).then((r) => r.json()).then((c) => { app.search = Boolean(c.search); show(); }).catch(() => {});
  if (app.code.length !== 5) return go('code');
  if (recall(`mvn.seat.${app.code}`) && app.name) return connect();
  if (await isOpen(app.code)) go('join');
  else go('code', { wrong: 'That Night isn’t open. Check the code on the TV.' });
}

async function isOpen(code) {
  try {
    const answer = await fetch(`${RELAY}/api/rooms/${code}`);
    // A busy answer isn't a no. Let the join itself find out.
    return answer.status !== 404;
  } catch {
    return true;
  }
}

function go(screen, more = {}) {
  Object.assign(app, { wrong: null, busy: false }, more, { screen });
  show();
  scrollTo(0, 0);
}

const tidyCode = (text) => text.toUpperCase().replace(LETTERS, '').slice(0, 5);

// MARK: the line to the host

function connect() {
  const seat = keep(`mvn.seat.${app.code}`, makeId);
  const token = keep(`mvn.token.${app.code}`, () => makeId() + makeId());
  link?.stop();
  setLine(null);
  go('night');
  link = new Link(`${RELAY.replace('http', 'ws')}/api/rooms/${app.code}/guest?seat=${seat}&token=${token}`, {
    open() {
      sayHello();
      if (app.line === 'dropped') setLine(null);
      show();
    },
    message: hear,
    away(tooFast) {
      setLine('dropped');
      failWaiting();
      if (tooFast) toast('Slow down a second.');
      show();
    },
    closed: finish,
  });
}

const sayHello = () => link.send({ t: 'hello', v: 1, name: app.name });

function hear(message) {
  switch (message.t) {
    case 'view':
      if (app.view && message.rev < app.view.rev) return;
      takeView(message);
      break;
    case 'ack': {
      const done = waiting.get(message.id);
      waiting.delete(message.id);
      done?.(message.ok ? null : message.error || 'That didn’t work. Try again.');
      break;
    }
    case 'list':
      if (waiting.delete(message.id)) picker.list = message.items ?? [];
      break;
    case 'bye':
      if (message.reason === 'name') {
        link.stop();
        return go('join', { wrong: message.text, view: null });
      }
      endNight(message.text, { retry: message.reason === 'full' || message.reason === 'old_page' });
      return;
    case 'relay':
      if (message.status === 'host_away') { setLine('host'); failWaiting(); }
      if (message.status === 'host_back') {
        setLine(null);
        // Said while the host was gone, the first hello never arrived.
        sayHello();
      }
      break;
    default:
      return;
  }
  show();
}

/** Whose line is down: 'host', 'dropped' or null. Says more if it lasts. */
function setLine(line) {
  if (app.line === line) return;
  clearTimeout(app.lineTimer);
  Object.assign(app, { line, longWait: false });
  if (line) app.lineTimer = setTimeout(() => { app.longWait = true; show(); }, LONG_WAIT);
}

function takeView(view) {
  const before = app.view;
  app.view = view;
  setLine(null);
  if (view.phase !== before?.phase || view.round !== before?.round) {
    scrollTo(0, 0);
    scoring = null;
    if (view.phase !== 'watching' || view.round !== before?.round) picker = {};
    if (view.phase === 'picking') buzz();
  }
  if (view.watching?.video.id !== mine.video) {
    mine = { video: view.watching?.video.id };
    scrollTo(0, 0);
  }
  if (view.ranking && !view.ranking.locked) {
    if (!draft?.covers(view.ranking.items) || draft.round !== view.round) {
      draft = Object.assign(new Draft(view.ranking.items), { round: view.round });
    }
  } else {
    draft = null;
  }
  if (view.results) {
    // A phone with the wrong time still gets its reveal.
    if (!before?.results) revealAt = Date.now() + Math.min(LONGEST_COUNTDOWN, Math.max(0, view.results.spoilerUntil - Date.now()));
    setTimeout(show, Math.max(0, revealAt - Date.now()) + 30);
  }
  if ((view.picking && !view.picking.mine) || view.watching?.canPick) askForList();
  sendUnsent();
}

function finish(code) {
  const say = {
    4001: ['This Night has ended.', {}],
    4002: ['This seat belongs to another phone.', { fresh: true }],
    4003: ['This Night is full.', { retry: true }],
    4004: ['The host removed you from this Night.', {}],
    4005: ['This Night is open in a newer tab.', { here: true }],
  }[code];
  endNight(...say);
}

function endNight(text, { fresh, retry, here } = {}) {
  link?.stop();
  failWaiting();
  setLine(null);
  if (app.view?.results) {
    // Keep the winner on their phone after the host packs up.
    app.packedUp = true;
    return show();
  }
  go('over', { over: { text, fresh, retry, here } });
}

/** Sends something the host answers. Resolves to null, or to what went wrong. */
function ask(message) {
  return new Promise((done) => {
    const id = `m${requests += 1}`;
    if (!link?.send({ ...message, id })) return done(LOST);
    waiting.set(id, done);
    setTimeout(() => {
      if (waiting.delete(id)) done(LOST);
    }, 15_000);
  });
}

/** A score or a guess. If the line is down it's kept, and goes when it's back. */
async function tell(message, what) {
  const { video } = mine;
  unsent.delete(message.t);
  const wrong = app.line ? LOST : await ask(message);
  if (wrong !== LOST) return settle(wrong, video, what);
  // Only the newest one counts, and only while that video is still on.
  if (mine.video === video && mine[what] === message[what]) unsent.set(message.t, [message, what]);
}

function sendUnsent() {
  for (const [kind, [message, what]] of [...unsent]) {
    unsent.delete(kind);
    if (message.video === mine.video) tell(message, what);
  }
}

function failWaiting() {
  for (const done of [...waiting.values()]) done(LOST);
  waiting.clear();
}

function askForList() {
  if (picker.list || picker.asked) return;
  const here = picker;
  here.asked = true;
  setTimeout(() => { here.slow = true; show(); }, 5000);
  const id = `m${requests += 1}`;
  const retry = () => { here.asked = false; };
  if (!link?.send({ t: 'list', id })) return retry();
  waiting.set(id, retry);
}

// MARK: taps

const taps = {
  async clip() {
    try {
      byId('link').value = await navigator.clipboard.readText();
      picker.wrong = null;
    } catch {
      byId('link').focus();
    }
    show();
  },
  choose: (videoID) => lockIn(videoID),
  jump(to) {
    const reel = byId('reel');
    const at = (Number(to) + reel.children.length) % reel.children.length;
    Object.assign(picker, { at, going: at });
    show();
    reel.scrollTo({ left: at * reel.clientWidth, behavior: still() ? 'auto' : 'smooth' });
  },
  open(what) {
    Object.assign(picker, { sheet: what, wrong: null });
    show();
    byId(what)?.focus();
  },
  shut() { picker.sheet = null; show(); },
  whole() { Object.assign(picker, { found: null, at: 0, going: null }); show(); byId('reel')?.scrollTo(0, 0); },
  rateOnly() { app.rateOnly = app.view.round; show(); scrollTo(0, 0); },
  addMine() { app.rateOnly = null; show(); scrollTo(0, 0); },
  step(what) { mine.step = what; show(); scrollTo(0, 0); },
  async rate(score) {
    mine.score = score;
    buzz();
    show();
    await tell({ t: 'rate', video: mine.video, score }, 'score');
  },
  async guess(who) {
    mine.who = who;
    mine.step = 'shout';
    buzz();
    show();
    await tell({ t: 'guess', video: mine.video, who }, 'who');
  },
  async skip() {
    const { video } = mine;
    mine.voted = true;
    show();
    settle(await ask({ t: 'skip', video }), video, 'voted');
  },
  react(shout, button) {
    if (Date.now() - lastReact < 500) return;
    lastReact = Date.now();
    if (link?.send({ t: 'react', shout })) fly(button);
    buzz();
  },
  pad(id) { scoring = scoring === id ? null : id; show(); },
  score(score) { draft.rate(scoring, score); scoring = null; buzz(); show(); },
  up(id) { draft.move(id, draft.order.indexOf(id) - 1); show(); },
  down(id) { draft.move(id, draft.order.indexOf(id) + 1); show(); },
  async lock() {
    app.busy = true;
    show();
    const wrong = await ask({ t: 'ballot', ...draft.message() });
    app.busy = false;
    if (wrong) toast(wrong);
    show();
  },
  leave() {
    if (!app.leaving) {
      app.leaving = true;
      setTimeout(() => { app.leaving = false; show(); }, 4000);
      return show();
    }
    link?.send({ t: 'leave' });
    link?.stop();
    forgetSeat();
    app.leaving = false;
    go('over', { view: null, over: { text: 'You left the Night.', rejoin: true } });
  },
  fresh() { forgetSeat(); go('join', { view: null }); },
  retry: () => connect(),
  other() { history.pushState(null, '', location.pathname); app.code = ''; go('code', { view: null }); },
};

/** Takes back a tap the host turned down. */
function settle(wrong, video, what) {
  if (!wrong || mine.video !== video) return;
  delete mine[what];
  if (what !== 'voted') mine.step = what === 'who' ? 'guess' : 'rate';
  toast(wrong);
  show();
}

async function lockIn(url) {
  if (picker.busy) return;
  const here = picker;
  Object.assign(here, { busy: url, wrong: null });
  show();
  const wrong = await ask({ t: 'pick', url });
  Object.assign(here, { busy: null, wrong });
  if (!wrong) buzz();
  else if (!here.sheet) toast(wrong);
  show();
}

const forms = {
  async code() {
    const code = tidyCode(byId('code').value);
    if (code.length !== 5) return go('code', { wrong: 'The code is 5 letters.' });
    app.busy = true;
    show();
    if (!(await isOpen(code))) return go('code', { wrong: 'That Night isn’t open. Check the code on the TV.' });
    app.code = code;
    history.pushState(null, '', `#${code}`);
    if (recall(`mvn.seat.${code}`) && app.name) connect();
    else go('join');
  },
  join() {
    const name = byId('name').value.trim().slice(0, 20);
    if (!name) {
      byId('name').focus();
      app.wrong = 'Type your name first.';
      return show();
    }
    app.name = name;
    store('mvn.name', name);
    document.activeElement?.blur();
    connect();
  },
  link() {
    const url = byId('link').value.trim();
    if (url) lockIn(url);
    else byId('link').focus();
  },
  async search() {
    const words = byId('search').value.trim();
    if (!words) return;
    const here = picker;
    here.searching = true;
    show();
    try {
      const answer = await fetch(`${RELAY}/api/search?code=${app.code}&q=${encodeURIComponent(words)}`);
      const body = await answer.json();
      here.found = answer.ok ? body.items : null;
      here.searchWrong = answer.ok ? null : body.error;
    } catch {
      here.searchWrong = 'Search didn’t answer. Paste a link or use the list.';
    }
    here.searching = false;
    if (here.found?.length) {
      Object.assign(here, { sheet: null, at: 0, going: null });
    } else if (here.found) {
      here.found = null;
      here.searchWrong = 'Nothing found on YouTube. Try other words.';
    }
    show();
  },
};

document.addEventListener('click', (event) => {
  const target = event.target.closest('[data-act]');
  if (target && !target.disabled) taps[target.dataset.act]?.(target.dataset.arg, target);
});
document.addEventListener('submit', (event) => {
  event.preventDefault();
  forms[event.target.id.replace('-form', '')]?.();
});
document.addEventListener('keydown', (event) => {
  if (event.target.id !== 'lookup' || event.key !== 'Enter') return;
  event.preventDefault();
  byId('lookup-go').click();
});
document.addEventListener('input', (event) => {
  if (event.target.id === 'code') event.target.value = tidyCode(event.target.value);
  if (event.target.id === 'link' && picker.wrong) picker.wrong = null;
  if (event.target.id === 'search' && picker.searchWrong) picker.searchWrong = null;
  if (app.wrong) app.wrong = null;
  show();
});
// A picture YouTube no longer has gets our own plain card. YouTube answers
// some of those with a tiny gray picture instead of an error.
const lose = ({ target }) => {
  if (target.localName !== 'img' || !target.src.startsWith('https:') || !target.src.includes('/vi/')) return;
  gone.add(target.src);
  show();
};
document.addEventListener('error', lose, true);
document.addEventListener('load', (event) => { if (event.target.localName === 'img' && event.target.naturalWidth === 120) lose(event); }, true);
addEventListener('popstate', () => location.reload());

// MARK: drawing

function show() {
  const parts = screens[app.screen]();
  document.getElementById('app').className = parts.look ?? '';
  draw(document.getElementById('app'), [
    app.screen === 'night' && app.line && h('p.bar', { key: 'bar', role: 'status' }, icon('wait'), h('span', lineSays())),
    parts.scene && scene(parts.scene),
    ...parts.nodes,
    footer(),
    app.toast && h('p.toast', { key: `toast-${app.toast}`, role: 'alert' }, app.toast),
  ].filter(Boolean));
  followFilm();
}

function lineSays() {
  if (app.line === 'host') return app.longWait ? 'Still waiting for the host’s phone. Ask them to open the app.' : 'The host’s phone dropped. Hang on.';
  if (navigator.onLine === false) return 'This phone is offline. You’re still in the Night.';
  return app.longWait ? 'Still trying. Check this phone’s internet.' : 'Getting you back in…';
}

const screens = {
  starting: () => ({ nodes: [h('main', { key: 'starting' })] }),

  code: () => ({
    scene: 'lot',
    nodes: [
      h('header.top', { key: 'top' }, h('span.pill', icon('host'), 'Music Video Night')),
      h('main.low', { key: 'code' },
        h('h1', 'Join the Night'),
        h('form.block', { id: 'code-form', novalidate: true },
          h('label', { for: 'code' }, 'Type the 5 letters on the TV'),
          h('div.field', icon('tv'), h('input.code', { id: 'code', autocomplete: 'off', autocapitalize: 'characters', spellcheck: 'false', maxlength: 5, enterkeyhint: 'go' })),
          app.wrong && h('p.wrong', { role: 'alert' }, app.wrong),
          h('button.big', { disabled: app.busy }, app.busy ? 'Looking…' : 'Next', !app.busy && icon('next')))),
    ],
  }),

  join: () => ({
    scene: 'lot',
    nodes: [
      h('header.top', { key: 'top' }, h('span.pill', icon('host'), 'Music Video Night'), h('span.pill', icon('tvon'), app.code)),
      h('main.low', { key: 'join' },
        h('h1', 'Join the Night'),
        h('ul.how',
          h('li', disc('pick'), 'Pick a video'),
          h('li', disc('rate'), 'Rate the rest'),
          h('li', disc('winner'), 'See who wins')),
        h('form.block', { id: 'join-form', novalidate: true },
          h('div.field', icon('person'), h('input', { id: 'name', value: app.name, maxlength: 20, placeholder: 'Your name', 'aria-label': 'Your name', autocomplete: 'given-name', autocapitalize: 'words', spellcheck: 'false', enterkeyhint: 'go' })),
          app.wrong && h('p.wrong', { role: 'alert' }, app.wrong),
          h('button.big', icon('join'), 'Join'))),
    ],
  }),

  over: () => ({
    scene: 'lot',
    nodes: [
      h('main.low', { key: 'over' },
        disc(app.over.here ? 'tv' : app.over.retry ? 'people' : app.over.fresh ? 'person' : 'leave'),
        h('h1', app.over.text),
        app.over.fresh && h('button.big', { act: 'fresh' }, 'Join as someone new'),
        app.over.retry && h('button.big', { act: 'retry' }, 'Try again'),
        app.over.here && h('button.big', { act: 'retry' }, 'Play here instead'),
        app.over.rejoin && h('button.big', { act: 'fresh' }, 'Join again'),
        h(app.over.retry || app.over.here || app.over.fresh || app.over.rejoin ? 'button.quiet' : 'button.big', { act: 'other' }, 'Join a different Night')),
    ],
  }),

  night() {
    const { view } = app;
    if (!view) return { scene: 'stage', nodes: [h('main.low', { key: 'joining' }, h('h1', 'Finding your Night'))] };
    const late = view.watching?.canPick && app.rateOnly !== view.round;
    const part = late ? picking(view, true) : (view.phase === 'lobby' || view[view.phase]) && phases[view.phase]?.(view) || { scene: 'stage', nodes: [h('main.low', { key: 'tv' }, h('h1', 'Watch the TV'))] };
    return { ...part, nodes: [top(view), ...part.nodes] };
  },
};

const phases = {
  lobby: (view) => ({
    scene: 'stage',
    nodes: [h('main.low', { key: 'lobby' },
      h('h1', `You’re in, ${view.me.name}`),
      h('p.soft', 'When everyone’s here, you’ll each pick a music video. Keep an eye on the TV.'),
      crew(view, (p) => (p.away ? ['Away', 'wait'] : p.host ? ['Hosting', 'host'] : ['In', 'check'])))],
  }),

  picking: (view) => picking(view, false),

  watching(view) {
    const w = view.watching;
    const score = mine.sliding ?? mine.score ?? w.rate?.score;
    const who = mine.who ?? w.guess?.who;
    const voted = mine.voted ?? w.skip?.voted;
    const guessed = w.guess?.options.find((p) => p.id === who);
    const step = w.mine ? 'mine' : mine.step ?? (score && who ? 'shout' : 'rate');
    const after = w.guess ? 'guess' : 'shout';
    const skip = w.skip && h('button.pill', { act: 'skip', disabled: voted, 'aria-label': voted ? 'You want to skip' : 'Skip this one' }, icon('skip'),
      voted ? `Skip, ${Math.max(w.skip.votes, 1)} of ${w.skip.needed}` : w.skip.votes > 0 ? `Skip, ${w.skip.votes} of ${w.skip.needed}` : 'Skip');
    const head = h('div.now', { key: 'now' }, h('span.pill', icon('tv'), w.paused ? 'Paused' : `${w.index} of ${w.count}`), w.canPick && h('button.pill', { act: 'addMine' }, icon('pick'), 'Add yours'), skip);
    const song = step === 'rate' || step === 'mine'
      ? h('section.song', { key: 'big' }, h('img.shot', { src: thumb(w.video.videoID, 'hqdefault'), alt: '' }), credit(w.video))
      : small(w.video);
    const walk = !w.mine && h('ol.walk', { key: 'walk' }, [['rate', 'Rate', score], w.guess && ['guess', 'Guess', who], ['shout', 'Say it', false]].filter(Boolean).map(([id, name, done]) =>
      h('li', { key: id, class: [id === step && 'here', done && 'done'].filter(Boolean).join(' ') },
        h('button', { act: 'step', arg: id, disabled: !score, 'aria-current': id === step && 'step' }, disc(done && id !== step ? 'check' : id === 'shout' ? 'sing' : id), name))));
    const shouts = w.shouts?.length > 0 && h('section.card.shouts', { key: 'react', role: 'group', 'aria-label': 'Send to the TV' },
      h('h2', 'Say it on the TV'),
      h('div', w.shouts.map((x, i) => h('button', { key: x, act: 'react', arg: x }, disc(SHOUTS[i] ?? 'sing'), x))));
    const steps = {
      mine: () => [h('section.card.secret', { key: 'mine' }, disc('lock'), h('div', h('h2', 'This one’s yours'), h('p.soft', 'Keep a straight face. Everyone else is rating it.'))), shouts],
      rate: () => [
        h('section.card.score-card', { key: 'rate' },
          h('div', score ? h('b', { key: 'score', 'aria-hidden': 'true' }, String(score)) : h('h1', { key: 'ask' }, 'Rate it'), h('p.soft', score ? 'Slide to change it' : 'Slide or tap a bar')),
          meter('rate', score)),
        h('div.end', { key: 'go' }, h('button.big', { act: 'step', arg: after, disabled: !score || mine.sliding }, w.guess ? 'Next: guess who picked it' : 'Next', icon('next')))],
      guess: () => [
        h('section.block', { key: 'guess' }, h('h1', 'Whose pick is it?'),
          h('div.who', { class: w.guess.options.length % 3 === 1 && 'pairs' }, w.guess.options.map((p) => h('button', { key: p.id, act: 'guess', arg: p.id, 'aria-pressed': String(p.id === who) }, face(view, p), h('span', p.name))))),
        h('div.end', { key: 'go' }, h('button.quiet', { act: 'step', arg: 'shout' }, 'No idea'))],
      shout: () => [
        h('section.gave', { key: 'gave' },
          h('button.card', { act: 'step', arg: 'rate' }, h('b', String(score ?? '–')), h('span', 'You gave it'), icon('edit')),
          w.guess && h('button.card', { act: 'step', arg: 'guess' }, guessed ? face(view, guessed) : disc('guess'), h('span', guessed?.name ?? 'No idea'), icon('edit'))),
        shouts],
    };
    return { nodes: [h('main', { key: `watch-${w.video.id}`, class: `watch ${step}` }, head, song, walk, steps[step]())] };
  },

  ranking(view) {
    const r = view.ranking;
    if (r.locked || !draft || r.items.length === 0) {
      return { scene: 'laundry', nodes: [h('main.low', { key: 'locked' },
        h('h1', r.locked ? 'Locked in' : 'Watch the TV'),
        h('p.soft', r.waitingOn > 0 ? `Waiting on ${r.waitingOn} more. The winner shows on the TV.` : 'Watch the TV. The countdown is on.'),
        crew(view, (p) => (p.done ? ['Locked in', 'check'] : p.away ? ['Away', 'wait'] : ['Ranking', 'order'])))] };
    }
    const left = draft.unrated.length;
    return { nodes: [h('main', { key: 'rank' },
      h('div.block', h('h1', left ? 'Score every song' : 'Put them in order'), h('p.soft', left ? 'The best one goes to the top by itself. You can change the order after.' : 'Best at the top. Use the arrows, or drag a song by its number.')),
      h('ol.rank', { id: 'rank' }, draft.order.map((id, i) => rankRow(draft.items.get(id), i))),
      h('div.end',
        h('button.big', { act: 'lock', disabled: !draft.complete || app.busy || Boolean(app.line) },
          app.busy ? 'Locking in…' : left > 0 ? `Score ${left} more to lock in` : 'Lock in my ranking', left === 0 && !app.busy && icon('lock'))))] };
  },

  results(view) {
    const { winner, standings, appStoreURL } = view.results;
    if (Date.now() < revealAt) {
      return { scene: 'laundry', nodes: [h('main.low', { key: 'countdown' }, disc('tv'), h('h1', 'Watch the TV'), h('p.soft', 'The countdown is on.'))] };
    }
    const own = standings.find((x) => x.mine);
    return { nodes: [h('main', { key: 'results' },
      winner
        ? h('section.winner',
          h('div.frame', h('img.shot', { src: thumb(winner.videoID, 'hqdefault'), alt: '' })),
          h('div.won', disc('winner'), h('div', h('h1', `${winner.picker} wins`), credit(winner)), h('b', winner.score ?? standings[0]?.score)),
          own && own.place > 1 && h('p.soft', `Your pick came ${ordinal(own.place)}, with ${own.score}.`))
        : h('h1', 'That’s the Night'),
      h('ol.card.table', standings.map((x) => h('li', { class: x.mine && 'mine' },
        h('b', String(x.place)),
        x.videoID && h('img.shot', { src: thumb(x.videoID), alt: '', loading: 'lazy' }),
        h('div', h('b', x.title), h('span', x.mine ? 'Your pick' : `${x.picker}’s pick`)),
        h('b', x.score)))),
      standings.some((x, i) => x.score === standings[i - 1]?.score) && h('p.soft.ties', 'Same score? More 10s goes first, then more first places, then the earlier pick.'),
      app.packedUp && h('p.soft', 'This Night has ended. Thanks for playing.'),
      safeStore(appStoreURL) && h('div.end', h('a.big', { href: appStoreURL, target: '_blank', rel: 'noopener' }, icon('host'), 'Host your own Night')))] };
  },
};

/** YouTube's own results for what was typed, or its front page. */
function lookupURL(words) {
  const text = words?.trim();
  if (!text) return 'https://m.youtube.com/';
  const plain = /video|lyrics|live|audio|remix|official|cover/i.test(text) ? text : `${text} music video`;
  return `https://www.youtube.com/results?search_query=${encodeURIComponent(plain)}`;
}

function picking(view, late) {
  const p = view.picking;
  if (p?.mine) {
    return { scene: 'stage', nodes: [h('main.low', { key: 'picked' },
      h('h1', 'Locked in'),
      small(p.mine, h('span.pill', icon('lock'), 'Secret')),
      h('p.soft', `Nobody can see it. ${p.lockedIn} of ${p.of} are in, and the videos start once everyone is.`),
      crew(view, (x) => (x.done ? ['Locked in', 'check'] : x.away ? ['Away', 'wait'] : ['Choosing', 'wait'])))] };
  }
  const typed = byId('link')?.value.trim();
  const videos = picker.found ?? picker.list ?? [];
  const at = Math.min(picker.at ?? 0, Math.max(0, videos.length - 1));
  const now = videos[at];
  return { nodes: [
    h('main.pick', { key: 'pick' },
      h('section.theme', disc('theme'), h('div', h('span.soft', late ? 'You can still add one' : 'Tonight’s theme'), h('h1', view.theme.name))),
      videos.length === 0 && (picker.slow || picker.list
        ? h('section.card.none', { key: 'none' }, disc('link'), h('div', h('h2', 'Bring your own'), h('p.soft', view.theme.prompt), h('p.soft', 'Find a video on YouTube, then paste its link here.')))
        : h('section.card.none', { key: 'loading', role: 'status' }, disc('wait'), h('p.soft', 'Getting tonight’s videos…'))),
      now && h('section.viewer', { key: 'viewer' },
        h('div.reel', { id: 'reel', key: picker.found ? 'found' : 'list', tabindex: 0, 'aria-label': 'Swipe to see more videos' }, videos.map((v) => h('img.shot', { key: v.videoID, src: thumb(v.videoID, 'hqdefault'), alt: v.title, loading: 'lazy' }))),
        h('div.title', { 'aria-live': 'polite' }, h('div', h('h2', now.title), h('span.soft', [now.artist ?? now.channel, now.year].filter(Boolean).join(', '))), h('span.pill', `${at + 1} of ${videos.length}`)),
        videos.length > 1 && h('div.film', { id: 'film' }, videos.map((v, i) => h('button', { key: v.videoID, act: 'jump', arg: i, 'aria-label': v.title, 'aria-current': i === at && 'true' }, h('img', { src: thumb(v.videoID), alt: '', loading: 'lazy' }))))),
      h('div.two', { key: 'more' },
        picker.found && h('button.quiet', { act: 'whole' }, 'Back to the list'),
        app.search && h('button.quiet', { act: 'open', arg: 'search' }, icon('search'), 'Search'),
        h('button.quiet', { act: 'open', arg: 'link' }, icon('link'), 'Paste a link'),
        late && h('button.quiet', { act: 'rateOnly' }, icon('rate'), 'Just rate')),
      now && h('div.end', { key: 'go' },
        h('button.big', { act: 'choose', arg: now.videoID, disabled: Boolean(picker.busy || app.line) }, picker.busy ? 'Checking it…' : 'Pick this one', !picker.busy && icon('pick')),
        videos.length > 1 && h('button.round', { act: 'jump', arg: at + 1, 'aria-label': 'Next video' }, icon('next')))),
    picker.sheet && h('div.sheet', { key: 'sheet', role: 'dialog', 'aria-modal': 'true', 'aria-label': picker.sheet === 'search' ? 'Search YouTube' : 'Paste a YouTube link' },
      h('section',
        picker.sheet === 'search'
          ? h('form.block', { key: 'search', id: 'search-form', novalidate: true },
            h('h1', 'Search YouTube'),
            h('input', { id: 'search', type: 'search', placeholder: 'Song or artist', 'aria-label': 'Search YouTube', enterkeyhint: 'search', autocomplete: 'off' }),
            picker.searchWrong && h('p.wrong', { role: 'alert' }, picker.searchWrong),
            h('button.big', { disabled: picker.searching }, picker.searching ? 'Searching…' : 'Search'))
          : h('form.block', { key: 'paste', id: 'link-form', novalidate: true },
            h('h1', 'Paste a link'),
            // Only opens YouTube's own page for the words typed. YouTube does
            // the searching; nothing is read back from it.
            h('div.paste',
              h('input', { id: 'lookup', placeholder: 'Artist or song', 'aria-label': 'Artist or song to look up on YouTube', autocomplete: 'off', enterkeyhint: 'search' }),
              h('a.quiet', { id: 'lookup-go', href: lookupURL(byId('lookup')?.value), target: '_blank', rel: 'noopener' }, 'Open YouTube')),
            h('p.soft', 'Find the video, tap Share, then Copy link. Come back here.'),
            h('div.paste',
              h('input', { id: 'link', type: 'url', inputmode: 'url', placeholder: 'youtu.be/…', 'aria-label': 'YouTube link', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false', enterkeyhint: 'go' }),
              !typed && navigator.clipboard?.readText && h('button.quiet', { type: 'button', act: 'clip' }, icon('paste'), 'Paste')),
            picker.wrong && h('p.wrong', { role: 'alert' }, picker.wrong),
            h('button.big', { disabled: !typed || Boolean(picker.busy || app.line) }, picker.busy ? 'Checking it…' : 'Pick this one')),
        h('button.quiet', { act: 'shut', disabled: Boolean(picker.busy) }, 'Back to the videos'))),
  ].filter(Boolean) };
}

// MARK: pieces

/** One of our own full-screen pictures, behind the words. */
const scene = (name) => h('div.scene', { key: `scene-${name}`, 'aria-hidden': 'true' }, h('img', { src: `${name}.webp`, alt: '' }));

const top = (view) => h('header.top', { key: 'top' }, h('span.me', face(view, view.me), view.me.name), h('span.pill', icon('tvon'), view.code));

/** One of our own icons, from icons.svg. */
const icon = (name) => h('span', { class: `icon i-${name}`, 'aria-hidden': 'true' });
const disc = (name) => h('span.disc', icon(name));

/** The five words come in this order whatever language they're in. */
const SHOUTS = ['banger', 'iconic', 'louder', 'cursed', 'sing'];

/** A person: initials in a circle, the same color on everyone's phone. */
function face(view, person) {
  const at = Math.max(0, view.players.findIndex((p) => p.id === person.id));
  const letters = person.name.trim().split(/\s+/).slice(0, 2).map((word) => [...word][0] ?? '').join('').toUpperCase();
  return h('span', { class: `face f${at % 5}`, 'aria-hidden': 'true' }, h('span', letters));
}

const crew = (view, state) => h('ul.crew', view.players.map((p) => {
  const [text, sign] = state(p);
  return h('li', { key: p.id, class: [p.away && 'away', sign === 'check' && 'done'].filter(Boolean).join(' ') },
    h('span.badge', face(view, p), h('i', icon(sign))), h('b', p.id === view.me.id ? 'You' : p.name), h('span.soft', text));
}));

const credit = (v) => h('p.credit', h('b', v.title), v.artist ?? v.channel);
const small = (v, more) => h('section.card.small', { key: 'small' }, h('img.shot', { src: thumb(v.videoID), alt: '' }), credit(v), more);

/** The score: a row of bars. Slide along it, or tap one. */
const meter = (act, score) => h('div.meter', {
  'data-meter': act, role: 'slider', tabindex: 0, 'aria-label': 'Score', 'aria-valuemin': 1, 'aria-valuemax': 10, 'aria-valuenow': score ?? 1, 'aria-valuetext': score ? `${score} of 10` : 'Not scored yet',
}, Array.from({ length: 10 }, (_, i) => h('i', { class: i < score && 'on', 'aria-hidden': 'true' }, String(i + 1))));

function rankRow(video, i) {
  const score = draft.scores.get(video.id);
  return h('li.card', { key: video.id, 'data-id': video.id, class: i === 0 && score && 'first' },
    h('div.row', { class: !score && 'unscored' },
      h('span.place', { 'data-grip': score && video.id }, score ? String(i + 1) : ''),
      h('img.shot', { src: thumb(video.videoID), alt: '' }),
      h('div.name', h('b', video.title), video.artist && h('span', video.artist)),
      h('button.score', { act: 'pad', arg: video.id, class: !score && 'none', 'aria-expanded': String(scoring === video.id), 'aria-label': score ? `Score ${score}. Change it` : `Score ${video.title}` }, score ? String(score) : 'Score'),
      h('div.arrows',
        h('button.arrow.up', { act: 'up', arg: video.id, disabled: !draft.canMove(video.id, -1), 'aria-label': `Move ${video.title} up` }, icon('up')),
        h('button.arrow.down', { act: 'down', arg: video.id, disabled: !draft.canMove(video.id, 1), 'aria-label': `Move ${video.title} down` }, icon('down')))),
    scoring === video.id && meter('score', mine.sliding ?? score));
}

function footer() {
  const inNight = app.screen === 'night' && app.view && !app.packedUp;
  return h('footer', { key: 'footer' },
    inNight && h('button', { act: 'leave' }, icon('leave'), app.leaving ? 'Tap again to leave' : 'Leave this Night'),
    h('p', 'Videos play on YouTube. By joining you agree to ',
      out('https://www.youtube.com/t/terms', 'YouTube’s Terms of Service'), '. ',
      out('https://policies.google.com/privacy', 'Google Privacy Policy'), '. ',
      out('https://couchcoopstudios.com/mvn/privacy.html', 'Our privacy policy'), '.'));
}

const out = (href, text) => h('a', { href, target: '_blank', rel: 'noopener' }, text);
const thumb = (videoID, size = 'mqdefault') => {
  const url = `https://img.youtube.com/vi/${encodeURIComponent(videoID)}/${size}.jpg`;
  return gone.has(url) ? 'blank.svg' : url;
};
const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const safeStore = (url) => typeof url === 'string' && url.startsWith('https://apps.apple.com/');
const ordinal = (n) => n + ({ one: 'st', two: 'nd', few: 'rd' }[new Intl.PluralRules('en', { type: 'ordinal' }).select(n)] ?? 'th');
const byId = (id) => document.getElementById(id);

function toast(text) {
  app.toast = text;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { app.toast = null; show(); }, 4000);
  show();
}

// MARK: swiping through videos

/** Whichever video the swipe stopped on is the one the button picks. */
document.addEventListener('scroll', ({ target }) => {
  if (target.id !== 'reel') return;
  const at = Math.round(target.scrollLeft / target.clientWidth);
  if (picker.going !== null && picker.going !== undefined) {
    if (at === picker.going) picker.going = null;
    return;
  }
  if (at === (picker.at ?? 0)) return;
  picker.at = at;
  show();
}, true);
document.addEventListener('pointerdown', ({ target }) => { if (target.closest('#reel')) picker.going = null; });

/** Keeps the current one in sight in the strip of small pictures. */
function followFilm() {
  const film = byId('film');
  const here = film?.querySelector('[aria-current]');
  if (!here || film.at === here) return;
  film.at = here;
  film.scrollTo({ left: here.offsetLeft - (film.clientWidth - here.clientWidth) / 2, behavior: still() ? 'auto' : 'smooth' });
}

function fly(button) {
  const box = button.getBoundingClientRect();
  const node = document.createElement('span');
  node.className = 'fly';
  node.append(button.querySelector('.disc').cloneNode(true));
  node.style.left = `${box.left + box.width / 2}px`;
  node.style.top = `${box.top}px`;
  node.addEventListener('animationend', () => node.remove());
  setTimeout(() => node.remove(), 1200);
  document.body.append(node);
}

const buzz = () => { try { navigator.vibrate?.(12); } catch { /* not allowed */ } };

// MARK: sliding along a level meter

document.addEventListener('pointerdown', (event) => {
  const bar = event.target.closest('[data-meter]');
  if (!bar || event.button > 0) return;
  const act = bar.dataset.meter;
  const box = bar.getBoundingClientRect();
  const at = (e) => Math.max(1, Math.min(10, Math.ceil(((e.clientX - box.left) / box.width) * 10)));
  const slide = (e) => {
    const score = at(e);
    if (mine.sliding === score) return;
    mine.sliding = score;
    buzz();
    show();
  };
  const done = (e) => {
    removeEventListener('pointermove', slide);
    removeEventListener('pointerup', done);
    removeEventListener('pointercancel', done);
    const score = mine.sliding;
    delete mine.sliding;
    if (e.type === 'pointerup' && score && bar.isConnected) taps[act](score);
    else show();
  };
  addEventListener('pointermove', slide);
  addEventListener('pointerup', done);
  addEventListener('pointercancel', done);
  slide(event);
});

document.addEventListener('keydown', (event) => {
  const act = event.target.dataset?.meter;
  const step = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[event.key];
  if (!act || !step) return;
  event.preventDefault();
  const now = act === 'rate' ? mine.score ?? app.view.watching?.rate?.score : draft?.scores.get(scoring);
  taps[act](Math.max(1, Math.min(10, (now ?? 0) + step)));
});

// MARK: dragging a song in the ranking

document.addEventListener('pointerdown', (event) => {
  const grip = event.target.closest('[data-grip]');
  if (!grip || !draft?.scores.has(grip.dataset.grip) || event.button > 0) return;
  const id = grip.dataset.grip;
  let from = event.clientY;
  const row = () => document.querySelector(`#rank [data-id="${CSS.escape(id)}"]`);
  const move = (e) => {
    const li = row();
    if (!li || !draft) return stop();
    li.classList.add('moving');
    let dy = e.clientY - from;
    // Swap with a neighbor once this row's middle passes its middle.
    for (const by of [-1, 1]) {
      const other = by < 0 ? li.previousElementSibling : li.nextElementSibling;
      if (!other || !draft.canMove(id, by)) continue;
      const gap = other.offsetTop - li.offsetTop;
      if (by * dy > Math.abs(gap) / 2 + 4) {
        const before = li.offsetTop;
        draft.move(id, draft.order.indexOf(id) + by);
        show();
        buzz();
        const jumped = row().offsetTop - before;
        from += jumped;
        dy -= jumped;
        break;
      }
    }
    row().classList.add('moving');
    row().style.transform = `translateY(${dy}px)`;
  };
  const stop = () => {
    removeEventListener('pointermove', move);
    removeEventListener('pointerup', stop);
    removeEventListener('pointercancel', stop);
    const li = row();
    if (li) { li.style.transform = ''; li.classList.remove('moving'); }
    show();
  };
  addEventListener('pointermove', move);
  addEventListener('pointerup', stop);
  addEventListener('pointercancel', stop);
});

// MARK: what the page remembers: seat, token and last name

function recall(key) { try { return localStorage.getItem(key); } catch { return null; } }
function store(key, value) { try { localStorage.setItem(key, value); } catch { /* private window */ } }
const unsaved = new Map();
function keep(key, make) {
  const value = recall(key) ?? unsaved.get(key) ?? make();
  unsaved.set(key, value);
  store(key, value);
  return value;
}
function forgetSeat() {
  for (const what of ['seat', 'token']) {
    unsaved.delete(`mvn.${what}.${app.code}`);
    try { localStorage.removeItem(`mvn.${what}.${app.code}`); } catch { /* private window */ }
  }
}
function makeId() {
  if (crypto.randomUUID) return crypto.randomUUID();
  const b = crypto.getRandomValues(new Uint8Array(16));
  b[6] = (b[6] & 15) | 64;
  b[8] = (b[8] & 63) | 128;
  const x = [...b].map((n) => n.toString(16).padStart(2, '0')).join('');
  return [x.slice(0, 8), x.slice(8, 12), x.slice(12, 16), x.slice(16, 20), x.slice(20)].join('-');
}

start();
