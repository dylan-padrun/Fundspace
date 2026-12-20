import { Icon, type IconName } from './Icon';
import { memo, useState } from 'react';
import type { ReactNode } from 'react';
import type { Result } from './api';

export function Field({
  label,
  name,
  type = 'text',
  required = false,
}: {
  label: string;
  name: string;
  type?: string;
  required?: boolean;
}) {
  return (
    <label>
      {label}
      <input type={type} name={name} required={required} />
    </label>
  );
}

export function Card({ title, icon, children }: { title: string; icon?: IconName; children: ReactNode }) {
  return (
    <section className="card">
      <h2>{icon && <Icon name={icon} size={23} />}{title}</h2>
      {children}
    </section>
  );
}

const purposeColumn = 'Zweck / Tätigkeit';
const researchColumns = ['Organisation', 'Rechtsform / Typ', 'Ort', purposeColumn];
const assessmentColumns = [...researchColumns, 'Bewertung', 'Begründung'];

function Purpose({ text }: { text: string }) {
  const [expanded, setExpanded] = useState(false);
  if (!text || text.length <= 180) return text || '–';
  const prefix = text.slice(0, 180);
  const boundary = prefix.lastIndexOf(' ');
  const preview = boundary > 120 ? prefix.slice(0, boundary) : prefix;
  return (
    <>
      {expanded ? text : preview + '…'}
      <button className="link purpose-toggle" aria-expanded={expanded} onClick={() => setExpanded(!expanded)}>
        {expanded ? 'Weniger anzeigen' : 'Mehr anzeigen'}
      </button>
    </>
  );
}

export const Grid = memo(function Grid({ rows, research = false }: { rows: Result[]; research?: boolean }) {
  const columns = research ? researchColumns : assessmentColumns;
  return (
    <div className="scroll" tabIndex={0} role="region" aria-label="Ergebnistabelle">
      <table>
        <thead>
          <tr>{columns.map((column) => <th scope="col" key={column}>{column}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row, index) => (
            <tr key={String(row.Organisation) + index}>
              {columns.map((column) => (
                <td key={column}>
                  <span className="cell-label" aria-hidden="true">{column}</span>
                  {research && column === purposeColumn ? <Purpose text={row[column]} /> : row[column]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
});

export function PageControls({
  page,
  total,
  onChange,
}: {
  page: number;
  total: number;
  onChange: (page: number) => void;
}) {
  const pages = Math.max(1, Math.ceil(total / 50));
  if (pages === 1 && page === 0) return null;
  return (
    <nav className="pagination" aria-label="Ergebnisseiten">
      <button disabled={page === 0} onClick={() => onChange(page - 1)}>
        <Icon name="back" size={17} /> Vorherige Seite
      </button>
      <span>
        Seite {page + 1} von {pages} · {total} Treffer
      </span>
      <button disabled={page + 1 >= pages} onClick={() => onChange(page + 1)}>
        Nächste Seite <Icon name="arrow" size={17} />
      </button>
    </nav>
  );
}

export function dateLabel(value?: string) {
  if (!value) return '';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? '' : date.toLocaleString('de-CH');
}

const tones: Record<string, string> = {
  Abgeschlossen: 'done',
  Läuft: 'running',
  Pausiert: 'paused',
  Unterbrochen: 'paused',
  'Pause angefordert': 'paused',
  'Downloadlimit erreicht': 'done',
  'Sicherung prüfen': 'error',
  Fehler: 'error',
};

export function researchStatusLabel(value: string) {
  return value === 'Abgeschlossen' || value === 'Downloadlimit erreicht' ? 'Erledigt' : value;
}

export function Status({ value }: { value: string }) {
  return <span className="status" data-tone={tones[value]}>{researchStatusLabel(value)}</span>;
}
