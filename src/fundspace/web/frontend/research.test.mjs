// Run from the frontend directory with node --test research.test.mjs.
import assert from 'node:assert/strict';
import { after, test } from 'node:test';
import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { createServer } from 'vite';

const server = await createServer({
  server: { middlewareMode: true, hmr: false, watch: null },
  optimizeDeps: { noDiscovery: true, include: [] },
});
const originalFetch = globalThis.fetch;
globalThis.fetch = () => { throw new Error('Unexpected HTTP request in offline test'); };
after(async () => {
  globalThis.fetch = originalFetch;
  await server.close();
});

const { ResearchOverview } = await server.ssrLoadModule('/src/researchOverview.tsx');
const { ResearchDetail } = await server.ssrLoadModule('/src/researchDetail.tsx');
const { Grid } = await server.ssrLoadModule('/src/components.tsx');
const { useAppState } = await server.ssrLoadModule('/src/useAppState.ts');
const { areaLabel } = await server.ssrLoadModule('/src/researchLabels.ts');
const render = (Component, props) => renderToStaticMarkup(createElement(Component, props));

const towns = Array.from({ length: 47 }, (_, id) => ({ name: 'Ort ' + id, canton: 'BE', bfsId: id }));
const sample = {
  id: 'example', title: towns.map((town) => town.name).join(', '), towns,
  forms: [{ uid: '1', name: { de: 'Stiftung' } }], status: 'Downloadlimit erreicht',
  date: '19.12.2026 14:20', saved: 94, limit: 100, processed: 100, estimated_total: 312,
  partial: true, interval_seconds: 30,
};
const list = {
  jobs: [sample], researchQuery: '', statusFilter: 'Alle Status', researchView: 'list',
  researchesLoaded: true, townIds: [], step: 0, listPage: 0, listSort: 'newest', archiveOpen: false,
};
const rows = [{ Organisation: 'Test', 'Zweck / Tätigkeit': 'Text '.repeat(80) + 'Ende' }];
const detail = (job) => render(ResearchDetail, {
  chosenJob: job, jobId: job.id, rows, resultMeta: { visible: 1, total: 1 }, resultPage: 0, query: '',
});

test('Short area labels keep all municipalities and legal forms searchable', () => {
  assert.equal(areaLabel({ ...sample, towns: towns.slice(0, 1) }), 'Ort 0 (BE)');
  assert.equal(areaLabel({ ...sample, towns: towns.slice(0, 2) }), 'Ort 0 und Ort 1 (BE)');
  assert.equal(areaLabel({ ...sample, towns: [...towns, { name: 'West', canton: 'VD' }] }), '48 Gemeinden · 2 Kantone');
  const output = render(ResearchOverview, list);
  assert.match(output, /Ort 0, Ort 1 und 45 weitere/);
  assert.doesNotMatch(output, /Ort 46|Ergebnisse öffnen/);
  assert.match(render(ResearchOverview, { ...list, researchQuery: 'ort 46' }), /Ort 46 \(BE\)/);
  assert.match(render(ResearchOverview, { ...list, researchQuery: '46 stiftung' }), /Ort 46 \(BE\)/);
  assert.match(render(ResearchOverview, { ...list, researchQuery: 'stiftung', statusFilter: 'Erledigt' }), /45 weitere/);
  assert.match(render(ResearchOverview, { ...list, researchQuery: 'verein' }), /Keine Recherche entspricht deiner Suche/);
  assert.match(detail(sample), /Ort 46 \(BE\)/);
  assert.match(detail(sample), /30 Sekunden/);
});

test('105 entries, archived items and page boundaries', () => {
  const jobs = Array.from({ length: 105 }, (_, i) => ({ ...sample, id: String(i) }));
  jobs.push({ ...sample, id: 'active', status: 'Läuft' }, { ...sample, id: 'archived', archived: true });
  const first = render(ResearchOverview, { ...list, jobs });
  assert.equal(first.match(/aria-describedby=/g).length, 25);
  assert.ok(first.indexOf('info-active') < first.indexOf('info-0'));
  assert.doesNotMatch(first, /info-archived/);
  assert.match(render(ResearchOverview, { ...list, jobs, listPage: 4 }), /101–106 von 106/);
  assert.match(render(ResearchOverview, { ...list, jobs, archiveOpen: true }), /info-archived/);
});

test('Only research results collapse purposes and omit the two assessment fields', () => {
  const output = detail(sample);
  assert.equal(output.match(/<td>/g).length, 4);
  assert.match(output, /Mehr anzeigen/);
  assert.doesNotMatch(output, /Ende|Begründung|<progress/);
  assert.match(output, /Die gewählte Anzahl wurde verarbeitet/);
  const analysis = render(Grid, { rows });
  assert.equal(analysis.match(/<td>/g).length, 6);
  assert.match(analysis, /Ende/);
  assert.match(analysis, /Begründung/);
});

test('Status-specific controls keep a single Excel action', () => {
  for (const [status, action, progress] of [
    ['Pausiert', 'Abruf fortsetzen', true], ['Unterbrochen', 'Abruf fortsetzen', false],
    ['Läuft', 'Abruf pausieren', true], ['Abgeschlossen', 'KI-Bewertung', false],
    ['Pause angefordert', 'Pause angefordert', true],
  ]) {
    const output = detail({ ...sample, status, partial: status !== 'Abgeschlossen' });
    assert.ok(output.includes(action));
    assert.equal(output.includes('<progress'), progress);
    assert.equal(output.match(/Recherche als Excel exportieren/g).length, 1);
    assert.match(output, /class="research-actions" role="group"/);
    assert.doesNotMatch(output, /Weitere Aktionen/);
    assert.doesNotMatch(output, />Teilstand</);
  }
  assert.match(detail({ ...sample, archived: true }), /Wiederherstellen/);
  assert.match(detail(sample), /Organisation ergänzen/);
  assert.match(detail(sample), /Archivieren/);
});

test('Navigation preserves collection, sorting, filter and page', () => {
  const steps = [
    (s) => s.switchArchive(),
    (s) => { s.setListSort('oldest'); s.setResearchQuery('West'); },
    (s) => s.setListPage(3),
    (s) => s.openResearch('test'),
    (s) => { assert.equal(s.page, 'Recherche'); s.goBack(); },
    (s) => {
      assert.equal(s.archiveOpen, true);
      assert.equal(s.listPage, 3);
      assert.equal(s.listSort, 'oldest');
      assert.equal(s.researchQuery, 'West');
      s.setStatusFilter('Erledigt');
    },
    (s) => assert.equal(s.listPage, 0),
  ];
  let index = 0;
  function Navigation() {
    steps[index++](useAppState());
    return null;
  }
  render(Navigation);
  assert.equal(index, steps.length);
});
