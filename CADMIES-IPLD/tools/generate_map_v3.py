#!/usr/bin/env python3
"""
File: generate_map_v3.py
Tool: CADMIES Mycelium Map Generator v3.0
Status: WAVE pre-v301 (candidate)
License: AGPLv3 with Commons Clause (inherits repo)

Purpose: Generate mycelium_map.html from normalized concepts.json.
New in v3.0:
  - Dark cosmic theme: starfield canvas, glass-morphism UI panels
  - 16 distinct domain colors (no legend collisions)
  - Node size scaled by connection degree
  - DeepSeek homage: top hub concepts carry the whale glyph (dive deep)
  - Smooth cinematic camera fit, refined typography (Space Grotesk + Inter)
  - Keeps v2.4.1 features: search, tooltips, concept cards, domain legend
    filter with ghosting, keyboard shortcuts, easter egg
Usage: python3 generate_map_v3.py <concepts.json> <out.html>
"""
import json, re, sys, html
from datetime import datetime, timezone
from collections import Counter

SRC = sys.argv[1] if len(sys.argv) > 1 else 'concepts.normalized.json'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'mycelium_map.html'
VERSION = '3.0'

DOMAIN_COLORS = {
    'Physics':        '#60A5FA',
    'Philosophy':    '#818CF8',
    'Biology':        '#34D399',
    'Mathematics':    '#F472B6',
    'Consciousness':  '#A78BFA',
    'Chemistry':      '#FBBF24',
    'Ethics':         '#F87171',
    'Computer Science': '#38BDF8',
    'Psychology':     '#2DD4BF',
    'Spirituality':   '#E879F9',
    'Neuroscience':   '#FB923C',
    'Sociology':      '#A3E635',
    'Economics':      '#EAB308',
    'Ecology':        '#4ADE80',
    'Medicine':       '#F43F5E',
    'General':        '#64748B',
}
EDGE_STYLES = {
    'builds_upon': {'color': '#34D399', 'style': 'solid',  'width': 2},
    'related_to':  {'color': '#FBBF24', 'style': 'solid',  'width': 1.5},
    'specializes': {'color': '#A78BFA', 'style': 'dashed', 'width': 2},
    'contradicts': {'color': '#F87171', 'style': 'solid',  'width': 3},
}
WHALE = '\U0001F40B'  # whale glyph
SPROUT = '\U0001F331'  # sprout glyph

# Nodes carrying the whale INSIDE their circle. FINAL LIST: gardener decision.
# final list is the gardener decision. Everyone else gets the sprout.
WHALE_NODES = set()  # empty until gardener decides the roster (2026-12-05)

def emoji_uri(ch, color_hex):
    '''Render emoji glyph as inline SVG data-URI for cytoscape background-image.'''
    import urllib.parse
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64">'
           + f'<text x="32" y="44" font-size="40" text-anchor="middle">{ch}</text></svg>')
    return 'data:image/svg+xml;charset=utf-8,' + urllib.parse.quote(svg)

def slug(name):
    return re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')

def load_graph():
    data = json.load(open(SRC))
    g = data['@graph']
    # guarantee unique slugs: append _2, _3 on collision (never lose a node)
    used = {}
    for x in g:
        s = slug(x['name'])
        if s in used:
            i = 2
            while f'{s}_{i}' in used: i += 1
            s = f'{s}_{i}'
            print(f'SLUG-DEDUP: "{x["name"]}" -> {s}')
        used[s] = x
        x['_sid'] = s
    # index by sid AND by cid
    by_sid, by_cid = used, {}
    for x in g:
        by_cid[x['termCode']] = x
    return data, g, by_sid, by_cid

def build_elements(g, by_sid, by_cid):
    # degree count (in+out)
    degree = Counter()
    raw_edges = []  # (src_x, tgt_x, kind, tgt_title)
    for x in g:
        for kind, lst in (x.get('relationships') or {}).items():
            for e in lst:
                tid = e['id']
                raw_edges.append((x, tid, kind, e.get('title', tid)))
    def resolve(tid):
        if tid in by_cid: return by_cid[tid]
        s = slug(tid.split('/')[-1])
        return by_sid.get(s)
    edges = []
    unresolved = []
    for src, tid, kind, title in raw_edges:
        tgt = resolve(tid)
        if tgt is None:
            unresolved.append((src['name'], tid)); continue
        if tgt is src: continue
        src_id, tgt_id = src['_sid'], tgt['_sid']
        edges.append({'data': {'id': f'{src_id}->{tgt_id}-{kind}',
                               'source': src_id, 'target': tgt_id,
                               'kind': kind, 'target_title': title}})
        degree[src_id] += 1
        degree[tgt_id] += 1
    hubs = {n for n, c in degree.most_common(10)}
    nodes = []
    for x in g:
        sid = x['_sid']
        d = DOMAIN_COLORS.get(x.get('domain', 'General'), '#64748B')
        deg = degree.get(sid, 0)
        label = x['name']
        glyph = WHALE if sid in WHALE_NODES else SPROUT
        bg = emoji_uri(glyph, d)
        nodes.append({'data': {
            'id': sid, 'label': label,
            'definition': x.get('description', ''),
            'domain': x.get('domain', 'General'), 'color': d,
            'degree': deg, 'is_hub': sid in hubs, 'bg': bg,
            'is_whale': sid in WHALE_NODES,
            'cid': x.get('termCode', ''),
        }})
    return nodes, edges, hubs, unresolved

TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CADMIES Mycelium Map v3</title>
<script src="https://unpkg.com/cytoscape@3.26.0/dist/cytoscape.min.js"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root {
  --bg-deep:#05070F; --glass:rgba(15,23,42,.72); --glass-border:rgba(148,163,184,.16);
  --text:#E2E8F0; --text-dim:#94A3B8; --accent:#818CF8;
}
* { margin:0; padding:0; box-sizing:border-box; }
html,body { height:100%; overflow:hidden; background:var(--bg-deep); color:var(--text);
  font-family:'Inter',system-ui,sans-serif; }
#stars { position:fixed; inset:0; z-index:0; }
#cy { position:fixed; inset:0; z-index:1; }
.glass { background:var(--glass); backdrop-filter:blur(14px); -webkit-backdrop-filter:blur(14px);
  border:1px solid var(--glass-border); border-radius:14px;
  box-shadow:0 8px 32px rgba(0,0,0,.45); }
#info { position:fixed; top:14px; left:14px; z-index:50; padding:10px 16px; font-size:12px;
  color:var(--text-dim); }
#info b { color:var(--text); font-family:'Space Grotesk',sans-serif; letter-spacing:.4px; }
#info .whale-note { color:#7DD3FC; }
#searchWrap { position:fixed; top:14px; right:14px; z-index:50; padding:6px 8px 6px 14px;
  display:flex; gap:6px; align-items:center; }
#searchInput { background:transparent; border:none; outline:none; color:var(--text);
  font-size:13px; width:200px; font-family:'Inter',sans-serif; }
#searchInput::placeholder { color:var(--text-dim); }
#searchCount { font-size:11px; color:var(--text-dim); white-space:nowrap; }
#legend { position:fixed; bottom:14px; right:14px; z-index:50; width:216px; max-height:72vh;
  overflow-y:auto; padding:14px 16px; font-size:12px; transition:max-height .3s ease, padding .3s; }
#legend.collapsed { max-height:38px; overflow:hidden; padding:8px 14px; }
#legend h4 { margin:0 0 10px; font-family:'Space Grotesk',sans-serif; font-size:13px;
  color:var(--text); display:flex; justify-content:space-between; align-items:center; cursor:pointer; }
#legend h4 span.arrow { color:var(--text-dim); font-size:11px; }
.legend-item { display:flex; align-items:center; gap:9px; margin-bottom:6px; cursor:pointer; }
.legend-item:hover .color-box { transform:scale(1.35); }
.color-box { width:11px; height:11px; border-radius:50%; transition:transform .15s; }
.line-sample { width:20px; height:0; border-top-width:2px; }
.legend-item span { color:var(--text-dim); }
#legend hr { border:none; border-top:1px solid var(--glass-border); margin:9px 0; }
#tooltip { position:fixed; display:none; z-index:2000; max-width:280px; padding:10px 13px;
  font-size:12px; pointer-events:none; }
#tooltip b { display:block; font-size:13px; margin-bottom:3px; color:var(--text);
  font-family:'Space Grotesk',sans-serif; }
#tooltip small { color:var(--text-dim); line-height:1.45; }
#card { position:fixed; display:none; z-index:3000; width:340px; max-width:92vw; max-height:78vh;
  overflow-y:auto; padding:20px 22px; }
#card h3 { margin:0 0 4px; font-family:'Space Grotesk',sans-serif; font-size:17px; color:var(--text); }
#card .dom { font-size:11px; text-transform:uppercase; letter-spacing:.8px; color:var(--text-dim); margin-bottom:10px; }
#card .def { font-size:13px; line-height:1.6; color:var(--text); margin-bottom:12px; }
#card .rels { font-size:11.5px; color:var(--text-dim); border-top:1px solid var(--glass-border);
  padding-top:10px; }
#card .rels .tag { display:inline-block; margin:2px 6px 2px 0; padding:2px 8px; border-radius:20px;
  border:1px solid var(--glass-border); }
#card .close { position:absolute; top:8px; right:12px; cursor:pointer; color:var(--text-dim); }
#card .whale-badge { display:inline-flex; align-items:center; gap:6px; margin-bottom:8px;
  font-size:11px; color:#7DD3FC; }
#zoomers { position:fixed; bottom:14px; left:14px; z-index:50; display:flex; gap:6px; }
#zoomers button { width:36px; height:36px; border-radius:10px; border:1px solid var(--glass-border);
  background:var(--glass); color:var(--text); font-size:16px; cursor:pointer; transition:background .15s; }
#zoomers button:hover { background:rgba(129,140,248,.25); }
#resetBtn { position:fixed; bottom:58px; left:14px; z-index:50; }
#resetBtn button { padding:7px 14px; border-radius:10px; border:1px solid var(--glass-border);
  background:var(--glass); color:var(--text); font-size:11px; cursor:pointer; font-family:inherit; }
#resetBtn button:hover { background:rgba(129,140,248,.25); }
kbd { background:rgba(148,163,184,.15); border-radius:4px; padding:1px 5px; font-size:10px; }
</style>
</head>
<body>
<canvas id="stars"></canvas>
<div id="cy"></div>

<div id="info" class="glass">
  <b>CADMIES Mycelium Map</b> &middot; __NNODES__ concepts &middot; __NEDGES__ links &middot; v__VERSION__ &middot; __STAMP__
  <br><span class="whale-note">\U0001F40B whale hubs · DeepSeek homage · every concept grows from a sprout 🌱</span>
  &nbsp;<kbd>/</kbd> search &nbsp;<kbd>Esc</kbd> reset
</div>

<div id="searchWrap" class="glass">
  <input id="searchInput" type="text" placeholder="Search concepts…">
  <span id="searchCount"></span>
</div>

<div id="legend" class="glass">
  <h4 id="legendHead">Domains <span class="arrow">▾</span></h4>
  <div id="legendBody">
__LEGEND__
    <div class="legend-item"><span>🐋 whale hub · 🌱 sprout concept</span></div>
    <hr>
__EDGELEGEND__
  </div>
</div>

<div id="tooltip" class="glass"><b id="tt-title"></b><small id="tt-def"></small></div>

<div id="card" class="glass">
  <span class="close" id="cardClose">\u2715</span>
  <div id="cardWhale" class="whale-badge"></div>
  <h3 id="cardTitle"></h3>
  <div class="dom" id="cardDomain"></div>
  <div class="def" id="cardDef"></div>
  <div class="rels" id="cardRels"></div>
</div>

<div id="zoomers" class="glass-wrap" style="background:transparent;border:none;box-shadow:none;">
  <div style="display:flex;gap:6px;">
  <button id="zin" title="Zoom in">+</button>
  <button id="zout" title="Zoom out">\u2212</button>
  </div>
</div>
<div id="resetBtn"><button id="resetBtn2">\u21BA Reset view</button></div>

<script>
// ---------- STARFIELD ----------
(function(){
  var c=document.getElementById('stars'),x=c.getContext('2d');
  function rs(){c.width=innerWidth;c.height=innerHeight;}
  rs(); addEventListener('resize',rs);
  var N=Math.min(220,Math.floor(innerWidth*innerHeight/9000)),P=[];
  for(var i=0;i<N;i++)P.push({x:Math.random()*c.width,y:Math.random()*c.height,r:Math.random()*1.3+.2,a:Math.random()*.6+.15,tw:Math.random()*.02});
  function draw(ts){
    x.clearRect(0,0,c.width,c.height);
    for(var p of P){p.a+=Math.sin(ts*p.tw+p.x)*0.004;if(p.a<0.05)p.a=.05;
      x.globalAlpha=Math.abs(p.a);x.fillStyle='#CBD5E1';x.beginPath();x.arc(p.x,p.y,p.r,0,6.283);x.fill();}
    requestAnimationFrame(draw);
  }
  requestAnimationFrame(draw);
})();

// ---------- DATA ----------
var elements = { nodes: __NODES__, edges: __EDGES__ };

// ---------- CYTOSCAPE ----------
var cy = window.cytoscape ? cytoscape({
  container: document.getElementById('cy'),
  elements: elements,
  style: [{
    selector: 'node', style: {
      'background-color': 'data(color)',
      'label': 'data(label)',
      'width': 'mapData(degree, 0, 14, 26, 64)',
      'height': 'mapData(degree, 0, 14, 26, 64)',
      'font-size': 7, 'color': '#94A3B8',
      'text-valign': 'bottom', 'text-margin-y': 6,
      'text-max-width': 90, 'text-wrap': 'wrap',
      'border-width': 2, 'border-color': 'data(color)',
      'background-image': 'data(bg)',
      'background-width': '72%', 'background-height': '72%',
      'background-position': 'center',
      'transition-property':'width height border-width', 'transition-duration':.2
    }},{
    selector: 'node[is_hub]', style: {
      'border-width': 4, 'border-opacity': .9,
      'font-size': 8.5, 'font-weight': 700, 'z-index': 10
    }},{
    selector: 'edge', style: {
      'width': 'data(w)', 'line-color': 'data(c)',
      'line-style': 'data(ls)',
      'opacity': .28, 'curve-style': 'haystack', 'haystack-radius': .4
    }}],
  layout: {
    name: 'cose',
    idealEdgeLength: 110, nodeRepulsion: 6500, gravity: .22,
    numIter: 2200, animate: true, animationDuration: 1600,
    nodeOverlap: 18, randomize: true
  }
}) : null;

if (!cy) {
  document.getElementById('info').innerHTML =
    '<b>Map offline</b> — Cytoscape CDN unreachable. Check your connection.';
} else {

// adaptive label visibility
cy.on('zoom', function(){
  var z=cy.zoom();
  cy.style().selector('node').style({
    'font-size': Math.max(6.5, 7*(z/0.5)),
    'label': z > 0.35 ? 'data(label)' : ''
  }).update();
});

// zoom buttons
document.getElementById('zin').onclick=function(){cy.zoom({level:cy.zoom()*1.35,renderedPosition:{x:cy.width()/2,y:cy.height()/2}})};
document.getElementById('zout').onclick=function(){cy.zoom({level:cy.zoom()/1.35,renderedPosition:{x:cy.width()/2,y:cy.height()/2}})};

function resetView(){ cy.elements().style({'opacity':1,'border-width':2}); cy.fit(); cy.center(); }
document.getElementById('resetBtn2').onclick=resetView;

// concept card
var card=document.getElementById('card');
function esc(s){var d=document.createElement('div');d.textContent=s||'';return d.innerHTML;}
cy.on('tap','node',function(ev){
  var n=ev.target.data();
  document.getElementById('cardWhale').innerHTML = n.is_whale ? '\U0001F40B <span>whale hub — DeepSeek homage: dive deep</span>' : '';
  document.getElementById('cardTitle').textContent=n.label;
  document.getElementById('cardDomain').textContent=n.domain+(n.degree?' · '+n.degree+' links':'');
  document.getElementById('cardDef').textContent=n.definition;
  var rels='<b>Connections:</b><br>';
  var conn=cy.getElementById(n.id).connectedEdges();
  conn.forEach(function(e){ var o=e.source().id()===n.id?e.target():e.source();
    rels+='<span class="tag" style="border-color:'+e.data('c')+'">'+e.data('kind').replace(/_/g,' ')+' → '+esc(o.data('label'))+'</span>'; });
  document.getElementById('cardRels').innerHTML=conn.length?rels:'<i>Leaf concept — no links yet</i>';
  card.style.display='block';
  // highlight neighborhood
  var nb=cy.getElementById(n.id).closedNeighborhood();
  cy.elements().not(nb).style('opacity',.07);
  nb.style('opacity',1);
});
document.getElementById('cardClose').onclick=function(){card.style.display='none';resetView();};

// tooltip
var tt=document.getElementById('tooltip');
cy.on('mouseover','node',function(ev){var n=ev.target.data();
  document.getElementById('tt-title').textContent=n.label;
  document.getElementById('tt-def').textContent=n.domain;
  tt.style.display='block';});
cy.on('mousemove','node',function(ev){tt.style.left=(ev.renderedPosition.x+16)+'px';tt.style.top=(ev.renderedPosition.y+16)+'px';});
cy.on('mouseout','node',function(){tt.style.display='none';});
cy.on('tap',function(ev){ if(ev.target===cy){card.style.display='none';resetView();} });

// domain legend filter
var activeDomain=null;
function domainFilter(dom){
  activeDomain=(activeDomain===dom)?null:dom;
  cy.nodes().forEach(function(n){
    n.style({'opacity':(activeDomain&&n.data('domain')!==activeDomain)?0.06:1,
              'border-width':(n.data('domain')===activeDomain)?4:2});});
  cy.edges().forEach(function(e){
    var vis=!activeDomain||e.source().data('domain')===activeDomain||e.target().data('domain')===activeDomain;
    e.style('opacity',vis?0.35:0.03);});
}
document.querySelectorAll('.legend-item[data-domain]').forEach(function(el){
  el.addEventListener('click',function(){domainFilter(el.getAttribute('data-domain'));});
});

// mobile: compact layout on small screens
if (matchMedia('(max-width: 700px)').matches) {
  document.getElementById('legend').classList.add('collapsed');
  var la = document.querySelector('#legend .arrow'); if (la) la.textContent = '▴';
  document.getElementById('info').style.fontSize = '10px';
  document.getElementById('searchInput').style.width = '110px';
}

// legend collapse
document.getElementById('legendHead').onclick=function(){
  var l=document.getElementById('legend');l.classList.toggle('collapsed');
  var a=l.querySelector('.arrow');a.textContent=l.classList.contains('collapsed')?'▴':'▾';
};

// search
var si=document.getElementById('searchInput'), sc=document.getElementById('searchCount');
si.addEventListener('input',function(){
  var q=si.value.trim().toLowerCase();
  if(!q){cy.elements().style('opacity',1);sc.textContent='';return;}
  var hits=cy.nodes().filter(function(n){return n.data('id').indexOf(q)>=0||n.data('label').toLowerCase().indexOf(q)>=0;});
  cy.elements().style('opacity',.04);
  hits.closedNeighborhood().style('opacity',1);
  hits.style({'border-width':4});
  sc.textContent=hits.length+' found';
  if(hits.length&&hits.length<=6){cy.fit(hits,80);}
});
document.addEventListener('keydown',function(e){
  if(e.key==='/'&&document.activeElement!==si){e.preventDefault();si.focus();}
  if(e.key==='Escape'){resetView();si.value='';sc.textContent='';
    document.getElementById('legend').classList.remove('collapsed');}
});

// easter egg (kept from v2.4 lineage)
var buf=[];
document.addEventListener('keydown',function(e){
  if(e.key.length===1&&/[a-zA-Z]/.test(e.key)){
    buf.push(e.key.toLowerCase());if(buf.length>7)buf.shift();
    if(buf.join('')==='cadmies'){
      cy.style().selector('node').style({'background-color':'#FFD700','border-color':'#FF6600'}).update();
      var m=document.createElement('div');
      m.innerHTML='<div style="font-size:20px;font-weight:700;text-align:center">LET THE GOOD TIMES ROLL WITH CADMIES!</div><div style="font-size:12px;font-style:italic;color:#FFD700;text-align:center;margin-top:5px">homage to The Cars</div>';
      m.style.cssText='position:fixed;bottom:50px;left:50%;transform:translateX(-50%);background:linear-gradient(90deg,#FF6600,#FFD700);color:#000;padding:12px 24px;border-radius:50px;z-index:9999;font-family:monospace;box-shadow:0 0 24px rgba(255,102,0,.5)';
      document.body.appendChild(m);
      setTimeout(function(){m.remove();resetView();},3500);buf=[];
    }
  }
});
} // end if cy
</script>
</body>
</html>'''

def main():
    data, g, by_sid, by_cid = load_graph()
    nodes, edges, hubs, unresolved = build_elements(g, by_sid, by_cid)
    for e in edges:
        st = EDGE_STYLES.get(e['data']['kind'], {'color':'#64748B','style':'solid','width':1})
        e['data']['c'] = st['color']; e['data']['ls'] = st['style']; e['data']['w'] = st['width']
    legend_rows = []
    for dom, col in DOMAIN_COLORS.items():
        cnt = sum(1 for x in g if x.get('domain') == dom)
        if cnt == 0 and dom == 'General': continue
        legend_rows.append(
            f'    <div class="legend-item" data-domain="{html.escape(dom)}" title="click to isolate domain">'
            f'<div class="color-box" style="background:{col}"></div>'
            f'<span>{html.escape(dom)} ({cnt})</span></div>')
    edge_rows = []
    for kind, st in EDGE_STYLES.items():
        dash = 'dashed' if st['style'] == 'dashed' else 'solid'
        wt = '3px' if st['style'] == 'solid' and st['width'] >= 3 else '2px'
        edge_rows.append(
            f'    <div class="legend-item"><div class="line-sample" '
            f'style="border-top:{wt} {dash} {st["color"]}"></div>'
            f'<span>{kind.replace("_", " ")}</span></div>')
    stamp = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    out = (TEMPLATE
        .replace('__NODES__', json.dumps(nodes, separators=(',', ':')))
        .replace('__EDGES__', json.dumps(edges, separators=(',', ':')))
        .replace('__LEGEND__', '\n'.join(legend_rows))
        .replace('__EDGELEGEND__', '\n'.join(edge_rows))
        .replace('__NNODES__', str(len(nodes)))
        .replace('__NEDGES__', str(len(edges)))
        .replace('__VERSION__', VERSION)
        .replace('__STAMP__', stamp))
    open(OUT, 'w').write(out)
    print(f'wrote {OUT}: {len(nodes)} nodes, {len(edges)} edges, hubs={len(hubs)}')
    print('unresolved edge targets:', len(unresolved))

if __name__ == '__main__':
    main()
