/* MNEH v1 — cálculos descritivos sobre séries nacionais; não estima efeitos causais. */
(() => {
  'use strict';
  const host = document.getElementById('mneh');
  if (!host || typeof D === 'undefined') return;
  const byId = id => document.getElementById(id);
  const allSeries = new Map(D.series.map(s => [s.id, s]));
  const allRecords = D.registros;
  const fmt = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 2 });
  const integer = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 });
  const seriesLabels = {
    pib: 'PIB — crescimento real anual',
    pibpc: 'PIB per capita — crescimento real anual',
    ipca: 'IPCA anual',
    deflator: 'Deflator implícito do PIB — variação anual',
    pibnom: 'PIB a preços correntes',
    pibpcnom: 'PIB per capita a preços correntes',
    pop: 'População residente estimada'
  };
  const growthIds = new Set(['pib', 'pibpc', 'ipca', 'deflator']);
  const partialIds = new Set(['ipca']);
  let chartRows = [];

  function add(tag, attrs = {}, parent = host, text = '') {
    const node = document.createElement(tag);
    for (const [key, value] of Object.entries(attrs)) {
      if (key === 'class') node.className = value;
      else if (key === 'html') node.innerHTML = value;
      else node.setAttribute(key, value);
    }
    if (text !== '') node.textContent = text;
    parent.append(node);
    return node;
  }
  function cell(row, text, cls = '') {
    const td = document.createElement('td');
    td.textContent = text;
    if (cls) td.className = cls;
    row.append(td);
    return td;
  }
  function option(select, value, label) {
    const el = document.createElement('option'); el.value = value; el.textContent = label; select.append(el);
  }
  function val(n) { return Number.isFinite(n) ? fmt.format(n) : '—'; }
  function getYearRange(id) {
    const rows = allSeries.get(id).dados.filter(r => r.status !== 'parcial');
    return { min: rows[0]?.ano, max: rows.at(-1)?.ano };
  }
  function fullRows(id) { return allSeries.get(id).dados.filter(r => r.status !== 'parcial'); }
  function dataMap(id) { return new Map(fullRows(id).map(r => [r.ano, r])); }
  function daysInYear(y) { return (Date.UTC(y + 1, 0, 1) - Date.UTC(y, 0, 1)) / 86400000; }
  function parsePart(part, isEnd) {
    const exact = part.match(/^(\d{2})\/(\d{2})\/(\d{4})$/);
    if (exact) return { date: new Date(Date.UTC(+exact[3], +exact[2] - 1, +exact[1])), exact: true };
    const year = part.match(/^(\d{4})$/);
    if (year) return { date: new Date(Date.UTC(+year[1], isEnd ? 11 : 0, isEnd ? 31 : 1)), exact: false };
    return null;
  }
  function term(record) {
    const pieces = record.periodo.split(/[–—]/).map(s => s.trim());
    if (pieces.length < 2) return null;
    const start = parsePart(pieces[0], false);
    let end;
    if (/em exercício/i.test(pieces.slice(1).join(' '))) {
      const last = allSeries.get('ipca').dados.filter(r => r.status === 'parcial').at(-1);
      const parts = (last?.fim || '').split('-').map(Number);
      end = { date: parts.length === 2 && parts.every(Number.isFinite)
        ? new Date(Date.UTC(parts[0], parts[1], 0)) : new Date(Date.UTC(2026, 9, 31)), exact: false };
    } else end = parsePart(pieces[1], true);
    if (!start || !end || end.date < start.date) return null;
    return { start: start.date, end: end.date, exact: start.exact && end.exact };
  }
  function overlapWeight(range, year) {
    const a = Math.max(range.start.getTime(), Date.UTC(year, 0, 1));
    const b = Math.min(range.end.getTime() + 86400000, Date.UTC(year + 1, 0, 1));
    return Math.max(0, (b - a) / 86400000 / daysInYear(year));
  }
  function periodControls() {
    const years = [...new Set(D.series.flatMap(s => s.dados.map(r => r.ano)))].sort((a, b) => a - b);
    const from = byId('mneh-from'), to = byId('mneh-to');
    from.min = to.min = years[0]; from.max = to.max = years.at(-1);
    from.value = years[0]; to.value = years.at(-1);
  }
  function yearsFor(id) { return fullRows(id).map(r => r.ano); }
  function priceSeries(method) { return dataMap(method === 'ipca' ? 'ipca' : 'deflator'); }
  function priceIndex(year, base, method) {
    const rates = priceSeries(method);
    if (!rates.has(year) || !rates.has(base)) return null;
    let index = 1;
    const step = year > base ? 1 : -1;
    for (let y = step > 0 ? base + 1 : base; step > 0 ? y <= year : y > year; y += step) {
      const r = rates.get(y);
      if (!r || r.status === 'parcial' || !Number.isFinite(r.valor)) return null;
      const factor = 1 + r.valor / 100;
      if (factor <= 0) return null;
      index *= step > 0 ? factor : 1 / factor;
    }
    return index;
  }
  function adjustedValue(id, row, base, method) {
    if (!['pibnom', 'pibpcnom'].includes(id)) return row.valor;
    const index = priceIndex(row.ano, base, method);
    return index && index > 0 ? row.valor / index : null;
  }
  function indexValue(id, row, base, method) {
    if (['pibnom', 'pibpcnom'].includes(id)) {
      const now = adjustedValue(id, row, base, method);
      const baseRow = allSeries.get(id).dados.find(r => r.ano === base);
      const b = baseRow && adjustedValue(id, baseRow, base, method);
      return now != null && b ? 100 * now / b : null;
    }
    if (!growthIds.has(id)) {
      const b = allSeries.get(id).dados.find(r => r.ano === base && r.status !== 'parcial');
      return b && b.valor !== 0 ? 100 * row.valor / b.valor : null;
    }
    const map = dataMap(id);
    if (!map.has(base) || !map.has(row.ano)) return null;
    let factor = 1;
    if (row.ano > base) {
      for (let y = base + 1; y <= row.ano; y++) {
        const r = map.get(y); if (!r || 1 + r.valor / 100 <= 0) return null;
        factor *= 1 + r.valor / 100;
      }
    } else if (row.ano < base) {
      for (let y = base; y > row.ano; y--) {
        const r = map.get(y); if (!r || 1 + r.valor / 100 <= 0) return null;
        factor /= 1 + r.valor / 100;
      }
    }
    return factor * 100;
  }
  function meta(id) {
    const s = allSeries.get(id);
    return { source: s.dados[0]?.fonte || '', note: s.nota, unit: s.unidade };
  }
  function selectedRows(id, base, method, from, to, phase) {
    return allSeries.get(id).dados
      .filter(r => r.ano >= from && r.ano <= to && (!phase || phaseForYear(r.ano) === phase))
      .map(r => ({ ...r, normalized: adjustedValue(id, r, base, method), index100: indexValue(id, r, base, method) }));
  }
  function phaseForYear(year) {
    const phases = new Map();
    for (const record of allRecords) {
      const t = term(record); if (!t) continue;
      const weight = overlapWeight(t, year); if (!weight) continue;
      phases.set(record.fase, (phases.get(record.fase) || 0) + weight);
    }
    if (!phases.size) return 'Fase não identificada';
    const best = [...phases].sort((a, b) => b[1] - a[1]);
    return best.length > 1 && Math.abs(best[0][1] - best[1][1]) < .015 ? 'Transição entre fases' : best[0][0];
  }
  function weightedSummary(id, range, from, to) {
    const map = dataMap(id); let sum = 0, weight = 0, n = 0, prelim = 0;
    const included = [];
    for (let y = from; y <= to; y++) {
      const r = map.get(y); if (!r) continue;
      const w = overlapWeight(range, y); if (!w) continue;
      sum += r.valor * w; weight += w; n++; included.push(r);
      if (/preliminar/i.test(r.status)) prelim++;
    }
    return { mean: weight ? sum / weight : null, n, exposure: weight, prelim, included };
  }
  function termTable(id, from, to) {
    const tbody = byId('mneh-terms-body'); tbody.replaceChildren();
    const list = allRecords.map(record => ({ record, range: term(record) })).filter(x => x.range)
      .map(x => ({ ...x, sum: weightedSummary(id, x.range, from, to) }))
      .filter(x => x.sum.n)
      .sort((a, b) => b.range.end - a.range.end);
    for (const x of list) {
      const tr = document.createElement('tr');
      cell(tr, x.record.nome); cell(tr, x.record.periodo);
      cell(tr, `${x.sum.n} ano(s); ${val(x.sum.exposure)} ano-equivalente`);
      cell(tr, `${val(x.sum.mean)} ${meta(id).unit}`, 'num');
      cell(tr, x.range.exact ? 'Datas completas no registro' : 'Ao menos uma data apenas por ano/aberta');
      cell(tr, `${x.sum.prelim} observação(ões) preliminar(es)`);
      tbody.append(tr);
    }
    byId('mneh-term-count').textContent = `${list.length} gestão(ões) com observação no intervalo escolhido.`;
  }
  function phaseTable(id, rows) {
    const groups = new Map();
    for (const r of rows.filter(r => r.status !== 'parcial')) {
      const phase = phaseForYear(r.ano);
      if (!groups.has(phase)) groups.set(phase, []);
      groups.get(phase).push(r);
    }
    const tbody = byId('mneh-phases-body'); tbody.replaceChildren();
    [...groups.entries()].sort((a,b)=>a[0].localeCompare(b[0],'pt-BR')).forEach(([phase, data]) => {
      const mean = data.reduce((s,r)=>s+r.valor,0)/data.length;
      const tr = document.createElement('tr'); cell(tr, phase); cell(tr, `${data[0].ano}–${data.at(-1).ano}`); cell(tr, `${data.length} ano(s)`); cell(tr, `${val(mean)} ${meta(id).unit}`, 'num');
      cell(tr, `${data.filter(r=>/preliminar/i.test(r.status)).length} preliminar(es)`); tbody.append(tr);
    });
    byId('mneh-phase-count').textContent = groups.size < 2
      ? `A série escolhida cobre ${groups.size ? 'uma' : 'nenhuma'} fase documental no intervalo. O Atlas não contém séries comparáveis para os demais períodos históricos.`
      : `As fases são classificações herdadas das fichas cronológicas; não significam controle de regime, conjuntura herdada ou atribuição de efeito.`;
  }
  function compositeRows(from, to) {
    const ids = ['pib', 'pibpc', 'ipca'];
    const maps = ids.map(id => dataMap(id));
    const years = [];
    for (let y = from; y <= to; y++) if (maps.every(m => m.has(y))) years.push(y);
    const weights = ids.map((_, i) => Number(byId(`mneh-w${i}`).value));
    const totalW = weights.reduce((a,b)=>a+b,0);
    const ranks = ids.map((_, i) => new Map());
    for (const [i,id] of ids.entries()) {
      const sorted = years.map(y=>maps[i].get(y).valor).sort((a,b)=>a-b);
      for (const y of years) {
        const value = maps[i].get(y).valor;
        const less = sorted.filter(x=>x<value).length, equal = sorted.filter(x=>x===value).length;
        let p = sorted.length <= 1 ? 50 : 100 * (less + (equal - 1) / 2) / (sorted.length - 1);
        if (i === 2) p = 100 - p;
        ranks[i].set(y,p);
      }
    }
    return years.map(year => ({ year, score: totalW ? ids.reduce((sum,_,i)=>sum + ranks[i].get(year)*weights[i],0)/totalW : null,
      pib: maps[0].get(year), pibpc: maps[1].get(year), ipca: maps[2].get(year), phase: phaseForYear(year) }));
  }
  function renderComposite(from,to) {
    const rows = compositeRows(from,to), tbody = byId('mneh-composite-body'); tbody.replaceChildren();
    rows.forEach(r => { const tr=document.createElement('tr'); cell(tr,String(r.year)); cell(tr,r.phase); cell(tr,val(r.pib.valor),'num'); cell(tr,val(r.pibpc.valor),'num'); cell(tr,val(r.ipca.valor),'num'); cell(tr,val(r.score),'num'); tbody.append(tr); });
    byId('mneh-composite-count').textContent = rows.length
      ? `${rows.length} ano(s) com cobertura comum. O percentil é recalculado dentro do intervalo selecionado; ele não representa desempenho de um ministro.`
      : 'Não há anos com cobertura comum para as três séries no intervalo.';
    return rows;
  }
  function drawChart(rows, id, base, method) {
    const svg = byId('mneh-chart'); svg.replaceChildren();
    const data = rows.filter(r => Number.isFinite(r.index100)); chartRows = rows;
    if (!data.length) { svg.setAttribute('viewBox','0 0 800 300'); const t=document.createElementNS('http://www.w3.org/2000/svg','text'); t.setAttribute('x','400');t.setAttribute('y','150');t.setAttribute('text-anchor','middle');t.textContent='Índice indisponível: falta um ano-base ou uma observação de deflator.';svg.append(t);return; }
    const W=800,H=300,pad={l:72,r:25,t:20,b:43}, values=data.map(r=>r.index100);
    let low=Math.min(0,...values), high=Math.max(100,...values); if(high===low)high=low+1;
    const x=i=>pad.l+i*Math.max(1,W-pad.l-pad.r)/(data.length-1), y=v=>H-pad.b-(v-low)/(high-low)*(H-pad.t-pad.b);
    svg.setAttribute('viewBox',`0 0 ${W} ${H}`); svg.setAttribute('role','img'); svg.setAttribute('aria-label',`Índice base 100 da série ${seriesLabels[id]}`);
    for(let i=0;i<=4;i++){const v=low+(high-low)*i/4; const line=document.createElementNS(svg.namespaceURI,'line');line.setAttribute('x1',pad.l);line.setAttribute('x2',W-pad.r);line.setAttribute('y1',y(v));line.setAttribute('y2',y(v));line.setAttribute('stroke','#d9ded9');svg.append(line); const label=document.createElementNS(svg.namespaceURI,'text');label.setAttribute('x',pad.l-8);label.setAttribute('y',y(v)+4);label.setAttribute('text-anchor','end');label.textContent=val(v);svg.append(label);}
    const points=data.map((r,i)=>`${x(i)},${y(r.index100)}`).join(' '); const poly=document.createElementNS(svg.namespaceURI,'polyline');poly.setAttribute('points',points);poly.setAttribute('fill','none');poly.setAttribute('stroke','#155e63');poly.setAttribute('stroke-width','3');svg.append(poly);
    data.forEach((r,i)=>{const c=document.createElementNS(svg.namespaceURI,'circle');c.setAttribute('cx',x(i));c.setAttribute('cy',y(r.index100));c.setAttribute('r','4');c.setAttribute('fill',r.status==='parcial'?'#fff':'#155e63');c.setAttribute('stroke','#155e63');c.setAttribute('stroke-width','2');const title=document.createElementNS(svg.namespaceURI,'title');title.textContent=`${r.ano}: ${val(r.index100)} (base 100 em ${base}) · ${r.status}`;c.append(title);svg.append(c);if(i%Math.ceil(data.length/8)===0||i===data.length-1){const l=document.createElementNS(svg.namespaceURI,'text');l.setAttribute('x',x(i));l.setAttribute('y',H-12);l.setAttribute('text-anchor','middle');l.textContent=String(r.ano);svg.append(l);}});
  }
  function csvEscape(value) { const s = value == null ? '' : String(value); return /[;"\r\n]/.test(s) ? `"${s.replaceAll('"','""')}"` : s; }
  function download(filename, text, type) {
    const blob = new Blob([text],{type}); const link=document.createElement('a');link.href=URL.createObjectURL(blob);link.download=filename;document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(link.href),1000);
  }
  function render() {
    const id=byId('mneh-indicator').value, from=Number(byId('mneh-from').value), to=Number(byId('mneh-to').value), base=Number(byId('mneh-base').value), method=byId('mneh-deflator').value, phase=byId('mneh-phase-filter').value;
    const raw=allSeries.get(id), rows=selectedRows(id,base,method,from,to,phase);
    const visible=rows.filter(r=>Number.isFinite(r.normalized));
    const avg=visible.length?visible.reduce((s,r)=>s+r.normalized,0)/visible.length:null;
    byId('mneh-coverage').textContent=`${visible.length} de ${rows.length} observações com cálculo disponível`;
    byId('mneh-range').textContent=`${visible[0]?.ano ?? '—'}–${visible.at(-1)?.ano ?? '—'}`;
    byId('mneh-mean').textContent=avg==null?'—':`${val(avg)} ${['pibnom','pibpcnom'].includes(id)?`R$ (${base})`:raw.unidade}`;
    const partial=rows.filter(r=>r.status==='parcial').length, preliminary=rows.filter(r=>/preliminar/i.test(r.status)).length;
    byId('mneh-quality').textContent=`${preliminary} preliminar(es) · ${partial} parcial(is)`;
    byId('mneh-source').textContent=`Fonte: ${raw.dados[0]?.fonte||'não informada'} · ${raw.dados[0]?.local||''} ${raw.nota||''}`;
    byId('mneh-adjust-note').textContent=['pibnom','pibpcnom'].includes(id)
      ? `Valores nominais convertidos para poder de compra de ${base} pelo ${method==='ipca'?'IPCA (preços ao consumidor)':'deflator implícito do PIB (contas nacionais)'}. Anos parciais não entram na cadeia. Valores originais continuam no arquivo exportado.`
      : 'Série observada sem conversão monetária. Percentuais são taxas em %; diferenças entre taxas são pontos percentuais (p.p.).';
    const prior=allSeries.get(id).dados.find(r=>r.ano===from-1 && r.status!=='parcial');
    byId('mneh-prior').textContent=prior?`Referência descritiva no ano anterior ao intervalo (${prior.ano}): ${val(prior.valor)} ${raw.unidade}. Não representa condição herdada de uma gestão.`:'Não há observação completa no ano anterior ao intervalo escolhido.';
    const tbody=byId('mneh-years-body');tbody.replaceChildren();
    rows.forEach(r=>{const tr=document.createElement('tr');cell(tr,String(r.ano));cell(tr,val(r.valor),'num');cell(tr,val(r.normalized),'num');cell(tr,val(r.index100),'num');cell(tr,r.status);const src=cell(tr,'');if(r.fonte){const a=document.createElement('a');a.href=r.fonte;a.target='_blank';a.rel='noopener';a.textContent=r.local||'fonte';src.append(a);}tbody.append(tr);});
    drawChart(rows,id,base,method); phaseTable(id,rows); termTable(id,from,to); renderComposite(from,to);
    const needsBase=['pibnom','pibpcnom'].includes(id);
    byId('mneh-deflator-wrap').hidden=!needsBase;
    byId('mneh-base-label').textContent=needsBase?'Ano de preços-base':'Ano-base do índice 100';
    byId('mneh-status').textContent=`Cálculos atualizados para ${seriesLabels[id]}.`;
  }
  function makeExportRows() {
    const id=byId('mneh-indicator').value, from=Number(byId('mneh-from').value),to=Number(byId('mneh-to').value),base=Number(byId('mneh-base').value),method=byId('mneh-deflator').value;
    return { id,from,to,base,method,rows:selectedRows(id,base,method,from,to,'') };
  }
  const initial = `
    <div class="mneh-intro"><p>O Motor de Normalização Econômica Histórica (MNEH) acrescenta cálculos reproduzíveis às séries preservadas do Atlas. Compare apenas a mesma variável e unidade, ajuste o intervalo e examine a cobertura antes de interpretar os números.</p>
    <p class="mneh-warning"><strong>Limite central:</strong> os dados macroeconômicos disponíveis cobrem 1994–2026 para inflação e 2001–2024 para PIB, população e deflator. Eles não permitem avaliar ou atribuir resultados aos ministros. Comparações por gestão mostram somente indicadores nacionais observados durante a janela registrada; anos podem se sobrepor entre gestões. O painel não calcula parcela do PIB para gasto, receita ou dívida, pois esses numeradores não estão nos dados.</p></div>
    <div class="mneh-controls">
      <label for="mneh-indicator">Indicador nacional<select id="mneh-indicator"></select></label>
      <label id="mneh-base-label" for="mneh-base">Ano-base do índice 100<input id="mneh-base" type="number"></label>
      <label id="mneh-deflator-wrap" for="mneh-deflator">Índice de preços para conversão<select id="mneh-deflator"><option value="deflator">Deflator implícito do PIB</option><option value="ipca">IPCA</option></select></label>
      <label for="mneh-from">Ano inicial<input id="mneh-from" type="number"></label>
      <label for="mneh-to">Ano final<input id="mneh-to" type="number"></label>
      <label for="mneh-phase-filter">Fase documental<select id="mneh-phase-filter"><option value="">Todas as fases</option></select></label>
    </div>
    <div class="mneh-kpis"><div class="mneh-kpi"><strong id="mneh-coverage">—</strong>Cobertura calculável</div><div class="mneh-kpi"><strong id="mneh-range">—</strong>Anos observados</div><div class="mneh-kpi"><strong id="mneh-mean">—</strong>Média da série no intervalo</div><div class="mneh-kpi"><strong id="mneh-quality">—</strong>Qualidade documental</div></div>
    <p id="mneh-adjust-note" class="mneh-note"></p><p id="mneh-prior" class="mneh-note"></p>
    <h3>Índice base 100</h3><p class="mneh-note">Para taxas anuais, o índice encadeia os fatores (1 + taxa/100); para níveis monetários, compara valores já convertidos ao ano-base. Lacunas e anos parciais não são interpolados.</p><svg id="mneh-chart" class="mneh-chart" viewBox="0 0 800 300"></svg>
    <h3>Observações anuais</h3><div class="mneh-table-wrap"><table><thead><tr><th>Ano</th><th>Valor publicado</th><th>Valor normalizado</th><th>Índice (base 100)</th><th>Cobertura/fonte</th><th>Local</th></tr></thead><tbody id="mneh-years-body"></tbody></table></div>
    <h3>Comparação pelas fases registradas</h3><p id="mneh-phase-count" class="mneh-note"></p><div class="mneh-table-wrap"><table><thead><tr><th>Fase da cronologia</th><th>Intervalo observado</th><th>Cobertura</th><th>Média do indicador</th><th>Preliminares</th></tr></thead><tbody id="mneh-phases-body"></tbody></table></div>
    <h3>Indicadores durante gestões documentadas</h3><p class="mneh-note">A média é ponderada pela fração de cada ano-calendário dentro do período registrado. Como os indicadores são anuais, a fração presume distribuição uniforme dentro do ano. Gestões com datas apenas por ano ou abertas têm menor precisão. Este resultado descreve coincidência temporal e não mede contribuição, responsabilidade ou causalidade.</p><p id="mneh-term-count" class="mneh-note"></p><div class="mneh-table-wrap"><table><thead><tr><th>Nome no registro</th><th>Período documental</th><th>Cobertura</th><th>Média observada</th><th>Precisão temporal</th><th>Estado das fontes</th></tr></thead><tbody id="mneh-terms-body"></tbody></table></div>
    <h3>Sensibilidade a pesos e ao período</h3><p>Este índice ilustrativo combina percentis anuais de três indicadores sobre os anos com cobertura comum. Crescimento maior recebe percentil maior; inflação menor, percentil maior. O intervalo e os pesos mudam o resultado. Não é uma nota de governo nem uma estimativa causal.</p>
    <div class="mneh-controls"><label for="mneh-score-from">Início do intervalo do índice<input id="mneh-score-from" type="number"></label><label for="mneh-score-to">Fim do intervalo do índice<input id="mneh-score-to" type="number"></label></div>
    <div class="mneh-weights"><label>Crescimento real do PIB · peso <output id="mneh-o0">1</output><input id="mneh-w0" type="range" min="0" max="5" step="0.25" value="1"></label><label>Crescimento real do PIB per capita · peso <output id="mneh-o1">1</output><input id="mneh-w1" type="range" min="0" max="5" step="0.25" value="1"></label><label>Inflação menor · peso <output id="mneh-o2">1</output><input id="mneh-w2" type="range" min="0" max="5" step="0.25" value="1"></label></div>
    <p id="mneh-composite-count" class="mneh-note"></p><div class="mneh-table-wrap"><table><thead><tr><th>Ano</th><th>Fase documental</th><th>PIB real (%)</th><th>PIB per capita real (%)</th><th>IPCA (%)</th><th>Índice ilustrativo (0–100)</th></tr></thead><tbody id="mneh-composite-body"></tbody></table></div>
    <details><summary>Fórmulas, pressupostos e escopo</summary><ul><li><strong>Deflação:</strong> valor em preços do ano-base = valor nominal no ano t ÷ índice de preços relativo (t/base). O índice encadeia fatores anuais (1 + taxa/100), sem interpolação. O deflator implícito do PIB é o padrão para PIB; IPCA é alternativa de preços ao consumidor. Os dois conceitos não são intercambiáveis.</li><li><strong>Base 100:</strong> índice = 100 × valor normalizado no ano ÷ valor no ano-base. Para taxas de crescimento e preços, encadeiam-se fatores anuais; anos ausentes e parciais não são completados.</li><li><strong>Taxa média na gestão:</strong> soma(taxa anual × dias de sobreposição/dias no ano) ÷ soma das frações anuais. Isso é uma estimativa de exposição sob hipótese de distribuição uniforme, não uma observação subanual.</li><li><strong>Diferença entre taxas:</strong> taxa final − taxa inicial em pontos percentuais (p.p.); variação média = diferença ÷ anos entre as observações. Não se mistura com variação percentual relativa.</li><li><strong>Índice por pesos:</strong> para cada indicador, percentil médio dos empates entre os anos selecionados; inflação tem direção invertida. Índice = soma(percentil × peso) ÷ soma(pesos). Cada alteração de período recalcula os percentis.</li><li><strong>O que falta:</strong> séries homogêneas desde 1821, dados fiscais para proporções do PIB, variáveis de contexto herdado e internacional comparáveis, além de datas plenamente verificadas para toda a cronologia. O MNEH mantém os campos originais intactos.</li></ul></details>
    <p id="mneh-source" class="mneh-note"></p><div class="mneh-actions"><button id="mneh-csv">Exportar CSV</button><button id="mneh-json" class="secondary">Exportar JSON</button></div><p id="mneh-status" class="mneh-status" aria-live="polite"></p>`;
  host.innerHTML = initial;

  const selected = ['pib','pibpc','ipca','deflator','pibnom','pibpcnom','pop'];
  const select=byId('mneh-indicator'); selected.forEach(id=>option(select,id,seriesLabels[id]));
  const phaseSelect=byId('mneh-phase-filter'); [...new Set(allRecords.map(r=>r.fase))].sort((a,b)=>a.localeCompare(b,'pt-BR')).forEach(p=>option(phaseSelect,p,p));
  periodControls();
  const baseInput=byId('mneh-base'); const yearOpts=[...new Set(D.series.flatMap(s=>s.dados.filter(r=>r.status!=='parcial').map(r=>r.ano)))].sort((a,b)=>a-b);
  baseInput.min=yearOpts[0];baseInput.max=yearOpts.at(-1);baseInput.value=2024;
  byId('mneh-score-from').min=2001;byId('mneh-score-from').max=2024;byId('mneh-score-from').value=2001;
  byId('mneh-score-to').min=2001;byId('mneh-score-to').max=2024;byId('mneh-score-to').value=2024;
  ['mneh-indicator','mneh-base','mneh-deflator','mneh-from','mneh-to','mneh-phase-filter','mneh-score-from','mneh-score-to','mneh-w0','mneh-w1','mneh-w2'].forEach(id=>byId(id).addEventListener('input',()=>{
    ['mneh-w0','mneh-w1','mneh-w2'].forEach((w,i)=>byId(`mneh-o${i}`).textContent=byId(w).value);
    render();
  }));
  byId('mneh-csv').addEventListener('click',()=>{
    const {id,from,to,base,method,rows}=makeExportRows();
    const lines=[['ano','serie','valor_original','unidade_original','valor_normalizado','unidade_normalizada','indice_base_100','ano_base','deflator','status','inicio','fim','fonte','local','formula']];
    rows.forEach(r=>lines.push([r.ano,id,r.valor,meta(id).unit,r.normalized,['pibnom','pibpcnom'].includes(id)?`R$ do ano ${base}`:meta(id).unit,r.index100,base,method,r.status,r.inicio,r.fim,r.fonte,r.local,['pibnom','pibpcnom'].includes(id)?`valor_original / indice_de_preco_relativo(${r.ano},${base})`:`valor_original; indice encadeado conforme série`]));
    download(`mneh-${id}-${from}-${to}.csv`,'\uFEFF'+lines.map(row=>row.map(csvEscape).join(';')).join('\r\n'),'text/csv;charset=utf-8');
    byId('mneh-status').textContent='CSV exportado com valores originais, normalizados, cobertura, fonte e fórmula.';
  });
  byId('mneh-json').addEventListener('click',()=>{
    const selection=makeExportRows(), scoreFrom=Number(byId('mneh-score-from').value),scoreTo=Number(byId('mneh-score-to').value);
    const payload={motor:'MNEH',versao:'1.0',geradoEm:new Date().toISOString(),selecao:{serie:selection.id,nome:seriesLabels[selection.id],anoInicial:selection.from,anoFinal:selection.to,anoBase:selection.base,deflator:selection.method,pesos:{pib:+byId('mneh-w0').value,pibPerCapita:+byId('mneh-w1').value,inflacaoBaixa:+byId('mneh-w2').value},periodoIndice:{anoInicial:scoreFrom,anoFinal:scoreTo}},formula:{deflacao:'valor_nominal_t / indice_precos_relativo(t, ano_base)',base100:'100 * valor_normalizado_t / valor_normalizado_ano_base',indicePonderado:'soma(percentil_medio * peso) / soma(pesos); inflação em direção inversa',nota:'Resultados nacionais descritivos; sem atribuição causal.'},fonte:meta(selection.id),observacoes:selection.rows,indicePonderado:compositeRows(scoreFrom,scoreTo)};
    download(`mneh-${selection.id}-${selection.from}-${selection.to}.json`,JSON.stringify(payload,null,2),'application/json;charset=utf-8');
    byId('mneh-status').textContent='JSON exportado com parâmetros, fórmulas e observações.';
  });
  render();
})();
