// Builds the page out of plain objects and changes only what's different,
// so a keyboard stays up and a list doesn't jump when a new view arrives.
// Text always goes in as text, never as HTML.

/** h('button.big', { act: 'join' }, 'Join') */
export function h(tag, attrs, ...children) {
  if (attrs === null || typeof attrs !== 'object' || Array.isArray(attrs) || attrs.tag) {
    if (attrs !== undefined) children.unshift(attrs);
    attrs = {};
  }
  const [name, ...classes] = tag.split('.');
  const className = [...classes, attrs.class].filter(Boolean).join(' ');
  const { key, class: _, ...rest } = attrs;
  if (className) rest.class = className;
  return { tag: name || 'div', key, attrs: rest, children: children.flat(3).filter((c) => c !== null && c !== undefined && c !== false && c !== '') };
}

export function draw(parent, nodes) {
  const old = [...parent.childNodes];
  const keyed = new Map(old.filter((n) => n.mvnKey !== undefined).map((n) => [n.mvnKey, n]));
  const loose = old.filter((n) => n.mvnKey === undefined);
  const kept = new Set();
  const next = nodes.map((want) => {
    let node;
    if (want.tag && want.key !== undefined) node = keyed.get(want.key);
    else {
      const i = loose.findIndex((n) => fits(n, want));
      if (i >= 0) [node] = loose.splice(i, 1);
    }
    if (!node || !fits(node, want)) node = make(want);
    kept.add(node);
    patch(node, want);
    return node;
  });
  for (const node of old) if (!kept.has(node)) node.remove();
  next.forEach((node, i) => { if (parent.childNodes[i] !== node) parent.insertBefore(node, parent.childNodes[i] ?? null); });
}

const fits = (node, want) => (want.tag ? node.localName === want.tag && node.mvnKey === want.key : node.nodeType === 3);

function make(want) {
  if (!want.tag) return document.createTextNode('');
  const node = document.createElement(want.tag);
  if (want.key !== undefined) node.mvnKey = want.key;
  return node;
}

function patch(node, want) {
  if (!want.tag) {
    if (node.data !== String(want)) node.data = String(want);
    return;
  }
  const attrs = {};
  for (const [name, value] of Object.entries(want.attrs)) {
    if (value === undefined || value === null || value === false) continue;
    const real = name === 'act' || name === 'arg' ? `data-${name}` : name;
    attrs[real] = value === true ? '' : String(value);
  }
  for (const { name } of [...node.attributes]) if (!(name in attrs) && name !== 'style') node.removeAttribute(name);
  for (const [name, value] of Object.entries(attrs)) if (node.getAttribute(name) !== value) node.setAttribute(name, value);
  draw(node, want.children);
}
