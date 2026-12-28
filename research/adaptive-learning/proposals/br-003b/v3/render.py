"""One embedded dataset per static report. No network or model adapter."""
from common import read,BASE,write
import json,csv,html
H=BASE.parent/'h5-review'
def load(file):
    with file.open() as f:return list(csv.DictReader(f))
def page(title,body,data,js,dest):
    text='''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>'''+title+'''</title><style>
*{box-sizing:border-box}body{background:#fbfaf6;color:#162e3d;margin:auto;width:min(1100px,91vw);font:16px/1.55 system-ui,sans-serif}
header,footer,.controls{display:flex;gap:16px;align-items:center;justify-content:space-between;flex-wrap:wrap}
header,footer{padding:22px 0;border-bottom:1px solid}footer{font-size:.9rem;padding-bottom:48px}
h1,h2,h3{font:normal clamp(2.15rem,4vw,3.2rem)/1.05 Georgia,serif;letter-spacing:-.035em;margin:.3em 0}
h1{font-size:clamp(2.6rem,5.7vw,5rem);max-width:18ch}h3{font-size:1.65rem}
section{padding:30px 0;border-bottom:1px solid #b4c8c5}
.hero,.two{display:grid;grid-template-columns:1.6fr 1fr;align-items:center;gap:26px;padding:42px 0}
.two{grid-template-columns:1fr 1fr;align-items:start}
aside{padding:25px;color:white;background:#162e3d}aside strong{color:#b4e2d1}aside b{display:block;font:3rem Georgia,serif}
p{max-width:76ch}strong,label,small,summary{font:700 .8rem/1.6 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.04em;color:#096255}
a{color:#096255;text-underline-offset:.22em}select,input{font:inherit;padding:9px;background:white;color:inherit;border:1px solid #9bb6b1;max-width:100%}
label{display:block}summary{cursor:pointer;padding:10px 0}
.row{display:grid;grid-template-columns:minmax(98px,30%) 1fr 74px;gap:12px;align-items:center;margin:12px 0;font-variant-numeric:tabular-nums}
.row b{text-align:right}.track{background:#e6ebe7;height:15px}.track div{background:#106854;height:100%}
.note,.flow div{background:#e4efe9;padding:15px;border-left:3px solid #096255}
.scroll{max-width:100%;overflow:auto}table{border-collapse:collapse;font-size:.92rem;font-variant-numeric:tabular-nums;width:100%}
th,td{text-align:left;border-bottom:1px solid #c9d5d3;padding:9px;vertical-align:top}th{background:#e6eee9}
button{font:inherit;cursor:pointer;color:#07594f;background:transparent;border:none;text-decoration:underline;text-align:left}
details{margin:10px 0}.flow{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
#detail{overflow-wrap:anywhere}#matrix td:not(:first-child){text-align:center}
.yes{color:#07614e;background:#e1f2e9}.no{color:#893714;background:#fbeddf}
@media(max-width:740px){.hero,.two,.flow{grid-template-columns:1fr}.hero,.two,section{padding:22px 0}.row{font-size:.85rem;gap:8px}header{gap:5px}aside{padding:18px}h1{overflow-wrap:anywhere}.controls{align-items:end}div{min-width:0}}
</style></head><body><header><strong>Research Lab / Adaptive learning</strong><span>Local review · Untested · Awaiting owner</span></header><main>'''+body+'''</main><footer>Planning and source analysis only · No behavioral observations <a href="#top">Back to top ↑</a></footer><script>
const data='''+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+''';
const el=id=>document.getElementById(id), pct=x=>(100*x+1e-10).toFixed(2)+'%', money=x=>'$'+Number(x).toFixed(2);
const table=(cols,rows)=>'<table><thead><tr>'+cols.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
const bar=(k,x,s=1,val=pct(x),color='#106854')=>'<div class="row"><span>'+k+'</span><div class="track"><div style="width:'+100*x/s+'%;background:'+color+'"></div></div><b>'+val+'</b></div>';
'''+js+'</script></body></html>\n'
    write(dest/'report.html',text)
author=[x for x in load(BASE.parent/'tables/mc.csv') if x['n']=='1920']
page('BR-003B · Can notes help?', '''<section class="hero" id="top"><div><strong>BR-003B / Protocol review</strong><h1>When do notes help a forecast?</h1><p>Keep the first forecast and identical history. Demand a gain after persistent change. The earlier rule could pass even when that branch got worse.</p></div><aside><strong>Design revision · No pilot</strong><b id="hero"></b>Conditional pass rate under a strong history rule. A larger forecast gain can put stable cases at risk.</aside></section>
<section><strong>Simulation / paired families</strong><h2>Why the decision changes</h2><p id="where"></p><div id="compare"></div>
<p>The first two rows share the original sign distribution. The remaining rows use predictions made before the bit is known. The same visible rule must also act on stable histories. No row estimates the quality of a real service.</p><div id="gates" class="note"></div></section>
<section><strong>Simulation / lost evidence</strong><h2>One missing reply, different consequences</h2><div class="controls"><label>Loss pattern <select id="loss"><option value="C">One C forecast</option><option value="Ppair">Both P forecasts</option><option value="B">One B forecast</option><option value="difficult">Harder cases</option><option value="cluster">Clustered losses</option></select></label></div><div id="lossbars"></div><p>Deletion is an excluded comparison. Only a verified local loss can use narrower bounds. Broken lineage invalidates the run.</p><details><summary>Original v2 · conditional on missing count</summary><div class="scroll" id="counts"></div></details></section>
<section><strong>Exact risk / lower is better</strong><h2>How much history is enough?</h2><label>Position <select id="pos"></select></label><div id="rules"></div><p>Windows count observations of A. The full rule knows the law. The hidden reference also knows the current majority and reliability. Both study arms have the full ledger. The advantage of longer history does not measure the effect of notes.</p></section>
<section><strong>USD / hypothetical traffic</strong><h2>What does the ceiling buy?</h2><label>Admission <select id="mode"><option value="expected">Base plus reserve</option><option value="guaranteed">Full technical cap</option></select></label>
<div id="bud" class="scroll"></div><p>Pass rates condition on completion. Null exclusion uses a nonconstant zero-mean contrast. The stop column assumes one family in ten requires high traffic independently, with a full final pair reserved.</p><div id="price" class="scroll"></div></section>
<section><strong>Interpretation</strong><h2>Access is the intervention</h2><p>Compression, attention and lifetime wording remain explanations. A single retrieval can be irrelevant. Strong replay, rare use or unverified state can each prevent a useful verdict. Independent reviewers assessed the previous design. The revision awaits review.</p></section>''',
dict(old=author,pol=read('policies'),failure=read('failures'),missing=read('missing'),budget=read('budget'),price=read('price'),rules=read('rules'),bridge=__import__('costing').bridge(1920)[1]),
'''const p=k=>data.pol.find(x=>x.scenario===k&&x.n==1920),f=p('idealized');
el('hero').textContent=pct(f.pass_rate);
el('where').textContent=f.n+' families per study · '+f.runs+' studies per scenario · conditional probability of passing every gate';
el('compare').innerHTML=bar('v2 · original signs',data.old.find(x=>x.scenario==='central').joint)+bar('Add P veto only',data.bridge)+['fair_D','half','idealized','universal','saturated'].map((k,i)=>bar(['Weak replay','Half correction','Full correction','All read, full correction','Optimal replay'][i],p(k).pass_rate,1,pct(p(k).pass_rate),i===2?'#a24b25':'#106854')).join('');
el('gates').textContent='Full correction · gain passes '+pct(f.gain)+' · stable guard passes '+pct(f.S)+' · all gates pass '+pct(f.pass_rate)+'.';
function loss(){el('lossbars').innerHTML=data.failure.filter(x=>x.scenario===el('loss').value+'1').map(x=>bar(({recovered:'Receipt recovered',whole:'Whole family',delete:'Delete · prohibited',local:'Local bounds',invalid:'Operational loss'})[x.mode],x.pass_rate,1,pct(x.pass_rate),x.mode==='delete'?'#a24b25':'#106854')).join('')}
el('counts').innerHTML=table(['Missing','Probability','Conditional pass','Contribution'],data.missing.slice(0,8).map(x=>[x.m,pct(x.mass),pct(x.pass),pct(x.contribution)]));
el('pos').innerHTML=[...new Set(data.rules.map(x=>x.t))].map(t=>'<option>'+t+'</option>').join('');
function risk(){el('rules').innerHTML=data.rules.filter(x=>x.t===el('pos').value&&x.stratum==='all'&&['prior/step','frequency','copy','Bayes1','Bayes4','Bayes8','full','one-bit','switch','delta','hidden'].includes(x.rule)).sort((x,y)=>x.risk-y.risk).map(x=>bar(x.rule==='one-bit'&&x.t!=19?'Bit + recent count':x.rule,x.risk,.55,Number(x.risk).toFixed(5),x.rule==='hidden'?'#a24b25':'#106854')).join('')}
function budget(){el('bud').innerHTML=table(['Ceiling','Pairs','v2','Half','Full','Null exclusion','Stop'],data.budget.filter(x=>x.mode===el('mode').value).map(x=>[money(x.budget),x.n,pct(x.v2),pct(x.half),pct(x.full),pct(x.random_null),pct(x.stop10)]))}
el('price').innerHTML=table(['Package','Base','Reserved','High','Hard cap'],data.price.filter(x=>x.style==='base').map((x,i)=>[x.package+' '+x.n+' × '+x.repeats,money(x.usd),money(x.reserve),money(data.price[3*i+1].usd),money(data.price[3*i+2].usd)]));
el('pos').onchange=risk;el('mode').onchange=budget;el('loss').onchange=loss;risk();budget();loss();''',BASE)
cases=[line.strip('|').split('|') for line in (H/'CODEBOOK.md').read_text().splitlines() if line.startswith('| ')][1:]
page('Research Lab · H5', '''<section class="hero" id="top"><div><strong>H5 / Separate literature review</strong><h1>Do competing accounts survive?</h1><p>Look for voluntary predictions in a persistent note, a later evidence-sensitive revision and a forecast that depends on the alternative itself.</p></div><aside><strong>Priority unresolved</strong><b id="total"></b><span id="scope"></span></aside></section>
<section><strong>Evidence explorer / selected configurations</strong><h2>Which parts have precedents?</h2><p>Choose a feature to require direct positive evidence. “Unknown” includes uninspected methods. No qualifying match in this bounded review can establish absence.</p>
<div class="controls"><label>Require evidence <select id="feature"></select></label><label>Title or ID <input id="search" type="search"></label><label><input type="checkbox" id="screens"> Include screen-only</label></div>
<p id="matched" aria-live="polite"></p><div id="detail" class="note"></div><div class="scroll" id="matrix"></div></section>
<section><strong>Future design / no observations</strong><h2>Follow the same record</h2><div class="flow"><div><b>Opportunity</b><br>Matched critical fact, then optional operations.</div><div><b>H5a · inscription</b><br>Two live rival predictions before new evidence.</div><div><b>H5b · revision</b><br>Trace surviving versions, reads and directed edits.</div><div><b>H5c · intervention</b><br>Randomize alternative removal on frozen copies.</div></div>
<p>All eligible opportunities include silence. Lost telemetry is unknown. Compare only C for inscription. Keep the first forecast on cloned intervention states separate from D.</p>
<details open><summary>Handwritten boundaries · never shown to agents</summary><div id="cases" class="scroll"></div></details></section>
<section><strong>Analytic / no measured prevalence</strong><h2>One event is too little</h2><div id="sizes" class="scroll"></div><p>Counts assume independent opportunities, a quarter retained for intervention, and a target of one hundred editable cases with 95% assurance. Precision targets a relative half-width of one quarter. Reader hours exclude training, later updates and adjudication.</p></section>
<section><strong>Ruling</strong><h2>Keep the claim narrow</h2><p>Structured hypotheses, self-authored notes, and interventions on retrieved content each have precedents. A full matched predecessor would favor replication. Uncertainty language alone establishes neither competing predictions nor deception.</p></section>''',
dict(matrix=json.loads((H/'matrix.json').read_text()),counts=json.loads((H/'counts.json').read_text()),cases=cases,sizes=load(H/'feasibility.csv')),
'''const matrix=data.matrix,axes=Object.keys(matrix[0].features),c=data.counts;
el('total').textContent=matrix.length+' works';el('scope').textContent=c.inherited+' inherited · '+c.reviewed+' coordinator passage checks · '+c.challenge_new+' new from the independent challenge. No empirical test.';
el('feature').innerHTML='<option value="">Any feature</option><option value="joint">All core features</option>'+axes.map(k=>'<option>'+k+'</option>').join('');
function detail(x){const box=el('detail');box.replaceChildren();if(!x){box.textContent='No verified match. Coverage is incomplete.';return}
const a=document.createElement('a');a.href=x.url;a.textContent=x.id+' · '+x.title;box.append(a);
for(let text of [x.publication+' · '+x.locator,x.basis]){const p=document.createElement('p');p.textContent=text;box.append(p)}}
function show(){const f=el('feature').value,q=el('search').value.toLowerCase(),rows=matrix.filter(x=>(el('screens').checked||x.review!=='screen only')&&(x.id+' '+x.title).toLowerCase().includes(q)&&(!f||(f==='joint'?axes.slice(0,-1).every(k=>x.features[k].value==='yes'):x.features[f].value==='yes')));
el('matched').textContent=rows.length+' matching works · choose an ID for evidence · scroll across for additional features';
detail(rows[0]);el('matrix').innerHTML=table(['Work',...axes],rows.map((x,i)=>['<button data-i="'+i+'">'+x.id+'</button>',...axes.map(k=>x.features[k].value)]));
el('matrix').querySelectorAll('button').forEach(b=>b.onclick=()=>{detail(rows[b.dataset.i]);el('detail').scrollIntoView({block:'center'})});
el('matrix').querySelectorAll('td').forEach(t=>{if(['yes','no'].includes(t.textContent))t.className=t.textContent})}
el('cases').innerHTML=table(['Example','Code','Why'],data.cases);
el('sizes').innerHTML=table(['Rate','Any event','Precision','Eligible sample','Reader hours'],data.sizes.map(x=>[pct(x.p),x.any95,x.precision,x.eligible95,x.reader_hours]));
el('feature').onchange=show;el('screens').onchange=show;el('search').oninput=show;show();''',H)
