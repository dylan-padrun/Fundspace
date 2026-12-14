import { Icon, type IconName } from './Icon';
import { memo } from 'react';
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

export const Grid = memo(function Grid({ rows }: { rows: Result[] }) {
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            <th>Organisation</th>
            <th>Rechtsform / Typ</th>
            <th>Ort</th>
            <th>Zweck / Tätigkeit</th>
            <th>Bewertung</th>
            <th>Begründung</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={String(r.Organisation) + i}>
              <td>{r.Organisation}</td>
              <td>{r['Rechtsform / Typ']}</td>
              <td>{r.Ort}</td>
              <td>{r['Zweck / Tätigkeit']}</td>
              <td>{r.Bewertung}</td>
              <td>{r.Begründung}</td>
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
    <div className="actions">
      <button disabled={page === 0} onClick={() => onChange(page - 1)}>
        Vorherige 50
      </button>
      <span>
        Seite {page + 1} von {pages} · {total} Treffer
      </span>
      <button disabled={page + 1 >= pages} onClick={() => onChange(page + 1)}>
        Nächste 50
      </button>
    </div>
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
  'Downloadlimit erreicht': 'paused',
  'Sicherung prüfen': 'error',
  Fehler: 'error',
};

export function Status({ value }: { value: string }) {
  return <span className="status" data-tone={tones[value]}>{value}</span>;
}
