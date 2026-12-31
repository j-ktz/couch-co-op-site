// The ranking a guest is putting together. Same behavior as the app's
// BallotDraft.swift: the list is always sorted by score, unrated videos wait
// at the bottom, and a video that's moved takes a score that fits its new
// spot. So the order and the scores can never disagree.

export class Draft {
  constructor(items) {
    this.items = new Map(items.map((i) => [i.id, i]));
    this.order = items.map((i) => i.id);
    this.scores = new Map(items.filter((i) => valid(i.score)).map((i) => [i.id, i.score]));
    this.sort();
  }

  /** Whether this draft is about exactly these videos. */
  covers(items) {
    return items.length === this.items.size && items.every((i) => this.items.has(i.id));
  }

  get unrated() { return this.order.filter((id) => !this.scores.has(id)); }
  get complete() { return this.order.length > 0 && this.unrated.length === 0; }

  rate(id, score) {
    if (!this.items.has(id) || !valid(score)) return;
    this.scores.set(id, score);
    this.sort();
  }

  /** Moves a rated video to a place in the list (0 is the top). */
  move(id, to) {
    if (!this.scores.has(id)) return false;
    const rated = this.order.filter((x) => this.scores.has(x));
    const from = rated.indexOf(id);
    const slot = Math.max(0, Math.min(to, rated.length - 1));
    if (from === slot) return false;
    rated.splice(from, 1);
    rated.splice(slot, 0, id);
    const upper = slot > 0 ? this.scores.get(rated[slot - 1]) : 10;
    const lower = slot + 1 < rated.length ? this.scores.get(rated[slot + 1]) : 1;
    this.scores.set(id, Math.min(upper, Math.max(lower, this.scores.get(id))));
    this.order = [...rated, ...this.unrated];
    return true;
  }

  canMove(id, by) {
    const next = this.order[this.order.indexOf(id) + by];
    return this.scores.has(id) && next !== undefined && this.scores.has(next);
  }

  message() {
    return { order: [...this.order], scores: this.order.map((id) => this.scores.get(id)) };
  }

  sort() {
    const place = new Map(this.order.map((id, i) => [id, i]));
    this.order.sort((a, b) => (this.scores.get(b) ?? 0) - (this.scores.get(a) ?? 0) || place.get(a) - place.get(b));
  }
}

const valid = (score) => Number.isInteger(score) && score >= 1 && score <= 10;
