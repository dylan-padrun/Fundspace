import { useState } from 'react';

type Option<Id> = { id: Id; name: string; canton?: string };

type Props<Id> = {
  options: Option<Id>[];
  selected: Id[];
  query: string;
  search: (value: string) => void;
  change: (ids: Id[]) => void;
  forms?: boolean;
};

export function CatalogPicker<Id extends string | number>({
  options, selected, query, search, change, forms = false,
}: Props<Id>) {
  const [expanded, setExpanded] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const ids = new Set(selected);
  const term = query.trim().toLocaleLowerCase();
  const collator = new Intl.Collator('de-CH');
  const sorted = [...options].sort((a, b) => collator.compare(a.name, b.name));
  const visible = sorted.filter(({ name, canton }) =>
    `${name} ${canton ?? ''}`.toLocaleLowerCase().includes(term),
  );
  const chosen = sorted.filter(({ id }) => ids.has(id));
  const remove = (id: Id) => change(selected.filter((key) => key !== id));
  const placeholder = forms ? 'Rechtsform suchen' : 'Gemeinde oder Kanton suchen';

  return (
    <div className="picker">
      <div className="catalog">
        <input type="search" aria-label={placeholder} placeholder={placeholder}
          value={query} onChange={(event) => search(event.target.value)} />
        <div className="picker-info">
          <span role="status">{visible.length} von {options.length} angezeigt</span>
          {forms && (
            <button className="link" onClick={() => change(options.map(({ id }) => id))}>
              Alle {options.length} Rechtsformen auswählen{query.trim() && ', auch ausserhalb der Suche'}
            </button>
          )}
          <button className="link mobile-choice" aria-expanded={mobileOpen}
            aria-controls="chosen" onClick={() => setMobileOpen(!mobileOpen)}>
            {chosen.length} ausgewählt
          </button>
        </div>
        <button className="skip" onClick={() => document.getElementById('wizard-actions')?.focus()}>
          Zum Listenende
        </button>
        <div key={query} className="selection">
          {!visible.length && <p>Keine Treffer. Ändere den Suchbegriff.</p>}
          {visible.map(({ id, name, canton }) => (
            <label className="pick" key={id}>
              <input type="checkbox" checked={ids.has(id)} onChange={(event) =>
                event.target.checked ? change([...selected, id]) : remove(id)} />
              {name}
              {canton && <span>{canton}</span>}
            </label>
          ))}
        </div>
      </div>
      <aside id="chosen" className={mobileOpen ? 'expanded' : ''}>
        <h2>Deine Auswahl</h2>
        <p aria-live="polite">{chosen.length} ausgewählt</p>
        {!chosen.length && <p>{forms ? 'Noch keine Rechtsform ausgewählt.' : 'Noch keine Gemeinde ausgewählt.'}</p>}
        {(expanded ? chosen : chosen.slice(0, 5)).map(({ id, name, canton }) => {
          const label = canton ? `${name} (${canton})` : name;
          return (
            <button key={id} className="remove" aria-label={label + ' entfernen'} onClick={() => remove(id)}>
              {label}<span aria-hidden="true">×</span>
            </button>
          );
        })}
        {chosen.length > 5 && (
          <button className="link" aria-expanded={expanded} onClick={() => setExpanded(!expanded)}>
            {expanded ? 'Weniger anzeigen' : `Alle ${chosen.length} anzeigen`}
          </button>
        )}
        {chosen.length > 0 && <button className="link" onClick={() => change([])}>Auswahl aufheben</button>}
      </aside>
    </div>
  );
}
