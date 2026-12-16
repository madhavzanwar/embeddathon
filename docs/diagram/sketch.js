// Shared helpers for the hand-drawn diagrams (rough.js shapes + plain readable text).
const svg = document.getElementById('d');
const rc = rough.svg(svg);
const NS = 'http://www.w3.org/2000/svg';
let seed = 7;
const C = { // pastel fills
  blue:'#dbeafe', green:'#dcfce7', yellow:'#fef3c7', purple:'#ede9fe', pink:'#fce7f3',
  grey:'#f1f5f9', red:'#fee2e2', orange:'#fff7ed', ink:'#1e1e1e', p2:'#7c3aed', soft:'#475569', fb:'#db2777'
};
function add(el){ svg.appendChild(el); return el; }
function text(x, y, s, size=20, opts={}){
  const t = document.createElementNS(NS, 'text');
  t.setAttribute('x', x); t.setAttribute('y', y);
  t.setAttribute('font-size', size);
  t.setAttribute('font-weight', opts.weight || 500);
  t.setAttribute('text-anchor', opts.anchor || 'middle');
  if (opts.color) t.style.fill = opts.color;
  t.textContent = s; return add(t);
}
function lines(x, y, arr, size=19, gap=1.35, opts={}){
  arr.forEach((s, i) => text(x, y + i*size*gap, s, i===0 ? size+2 : size,
    {...opts, weight: i===0 ? 700 : 500, color: i===0 && opts.firstColor ? opts.firstColor : (i===0 ? opts.color : (opts.color || C.soft))}));
}
function box(x, y, w, h, fill, opts={}){
  return add(rc.rectangle(x, y, w, h, {
    fill, fillStyle: opts.fillStyle || 'solid', stroke: opts.stroke || C.ink,
    strokeWidth: opts.sw || 1.8, roughness: opts.roughness ?? 1.1, bowing: 1, seed: seed++,
    strokeLineDash: opts.dash ? [8, 8] : undefined
  }));
}
function card(x, y, w, h, fill, arr, opts={}){
  box(x, y, w, h, fill, opts);
  const size = opts.size || 19, gap = 1.35;
  const block = (arr.length - 1) * size * gap;
  lines(x + w/2, y + h/2 - block/2 + size*0.35, arr, size, gap, opts);
}
function p2card(x, y, w, h, arr, opts={}){ card(x, y, w, h, C.purple, arr, {stroke: C.p2, sw: 3, firstColor: C.p2, ...opts}); }
function diamond(cx, cy, w, h, arr, opts={}){
  add(rc.polygon([[cx, cy - h/2], [cx + w/2, cy], [cx, cy + h/2], [cx - w/2, cy]],
    {fill: opts.fill || C.orange, fillStyle: 'solid', stroke: C.ink, strokeWidth: 1.8, roughness: 1, seed: seed++}));
  const size = opts.size || 18, gap = 1.3, block = (arr.length - 1) * size * gap;
  arr.forEach((s, i) => text(cx, cy - block/2 + size*0.35 + i*size*gap, s, size, {weight: 700}));
}
function badge(x, y, n, fill){
  add(rc.circle(x, y, 40, {fill, fillStyle:'solid', strokeWidth:1.8, roughness:1, seed: seed++}));
  text(x, y + 8, n, 22, {weight: 700});
}
function arrow(x1, y1, x2, y2, opts={}){
  const o = {stroke: opts.color || C.ink, strokeWidth: opts.sw || 2, roughness: 0.9, seed: seed++};
  if (opts.dash) o.strokeLineDash = [8, 8];
  add(opts.curve ? rc.curve(opts.curve, o) : rc.line(x1, y1, x2, y2, o));
  const [px, py] = opts.curve ? opts.curve[opts.curve.length-2] : [x1, y1];
  const a = Math.atan2(y2 - py, x2 - px), L = 16, s = 0.45;
  add(rc.line(x2, y2, x2 - L*Math.cos(a - s), y2 - L*Math.sin(a - s), {...o, seed: seed++}));
  add(rc.line(x2, y2, x2 - L*Math.cos(a + s), y2 - L*Math.sin(a + s), {...o, seed: seed++}));
}
function label(x, y, s, size=17, color=C.soft, weight=600){ text(x, y, s, size, {color, weight}); }
function panel(x, y, w, h){ box(x, y, w, h, '#f8fafc', {sw:1.4, roughness:1.6, stroke:'#94a3b8'}); }
