const paths = {
  research: 'M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0Zm-2 5.5 5 5',
  collection: 'm3 7 9-4 9 4-9 4-9-4Zm0 5 9 4 9-4M3 17l9 4 9-4',
  chip: 'M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3M19 9h3m-3 6h3',
  open: 'm6 18 12-12M6 6h12v12',
  gallery: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  rows: 'M3 5h1m4 0h13M3 12h1m4 0h13M3 19h1m4 0h13',
  spark: 'M10 4c.9 6.3 2.4 7.8 8 9-5.6 1.2-7.1 2.7-8 9-1-6.3-2.4-7.8-8-9 5.6-1.2 7-2.7 8-9ZM19 2v6m-3-3h6',
  people: 'M3 21v-2a5 5 0 0 1 5-5h3a5 5 0 0 1 5 5v2M9.5 10a3.5 3.5 0 1 1 0-7 3.5 3.5 0 1 1 0 7ZM16 3a3.5 3.5 0 0 1 0 7m2 4a5 5 0 0 1 3 5v2',
  settings: 'M10 2h4l.6 2.6 2 .9L19 4.3l2.6 3.6-1.7 2 .2 2.2 2 1.6-1.6 4.1-2.7-.2-1.7 1.4-.2 2.6-4.2.6-1.2-2.4-2.1-.7L6 20.3l-3-3.2 1.5-2.3-.6-2.1-2.2-1.4 1-4.2h2.6L7 5.5 7.2 3 10 2ZM15.5 12a3.5 3.5 0 1 1-7 0 3.5 3.5 0 0 1 7 0Z',
  plus: 'M12 5v14M5 12h14',
  arrow: 'M4 12h16m-7-7 7 7-7 7',
  back: 'M20 12H4m7 7-7-7 7-7',
  down: 'm6 9 6 6 6-6',
  filter: 'M3 7h3m4 0h11M3 17h11m4 0h3M10 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0Zm8 10a2 2 0 1 1-4 0 2 2 0 1 1 4 0Z',
  pin: 'M20 10c0 5.5-8 12-8 12S4 15.5 4 10a8 8 0 1 1 16 0Zm-5 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z',
  database: 'M4 5c0-4 16-4 16 0S4 9 4 5Zm0 0v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0',
  key: 'M21 8a6 6 0 0 1-8 6L6 21H3v-4l7-7a6 6 0 1 1 11-2Zm-5-1 1 1',
  check: 'm4 12 5 5L20 6',
  download: 'M12 3v12m-5-5 5 5 5-5M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4',
  list: 'M4 4h16v16H4zM4 10h16M10 10v10M10 15h10',
  edit: 'm4 16 13-13 4 4L8 20l-5 1 1-5ZM14 6l4 4',
  delete: 'M4 7h16m-14 0 1 14h10l1-14M9 7V4h6v3m-5 4v6m4-6v6',
  building: 'M2 21h20M5 21V4a1 1 0 0 1 1-1h8a1 1 0 0 1 1 1v17m0-12h5v12M9 7h2m-2 4h2m-2 4h2',
};

export type IconName = keyof typeof paths;

export function Icon({ name, size = 20 }: { name: IconName; size?: number }) {
  return (
    <svg
      aria-hidden="true" width={size} height={size} viewBox="0 0 24 24"
      fill="none" stroke="currentColor" strokeWidth="1.85" strokeLinecap="round" strokeLinejoin="round"
    >
      <path d={paths[name]} />
    </svg>
  );
}
