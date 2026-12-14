import './marks.css';

// Use the same print in both views and on the detail page, even after filtering.
export function ResearchMark({ id }: { id: string }) {
  let hash = 0;
  for (const character of id) {
    hash = (Math.imul(hash, 31) + character.charCodeAt(0)) >>> 0;
  }
  const motif = hash % 6;
  const palette = (motif + Math.floor(hash / 6)) % 6;
  return (
    <span className={`print motif-${motif} palette-${palette}`} aria-hidden="true" />
  );
}
