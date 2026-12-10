/**
 * The icons of the menu of an election: the inner markup of a 16×16 SVG drawn with a stroke of the text color
 * (fill none, stroke-width 2, square ends). The menu and the front page use the same drawing for the same section.
 */
export const navIcons = {
  // A page with lines: a program.
  programs: '<path d="M3 1.5h7l3 3v10H3z"/><path d="M10 1.5v3h3M5.5 8h5M5.5 11h5"/>',
  // A building with columns, like the Congress: the parties of the whole country.
  national: '<path d="M1.2 6.8 8 1.8 14.8 6.8z" fill="currentColor" stroke="none"/><path d="M4 7.8v5M8 7.8v5M12 7.8v5"/><path d="M2.2 13.8h11.6"/>',
  // A map pin: the parties of one territory.
  regional: '<path d="M8 14.5s4.8-4.2 4.8-8a4.8 4.8 0 0 0-9.6 0c0 3.8 4.8 8 4.8 8z"/><circle cx="8" cy="6.5" r="1.6" fill="currentColor" stroke="none"/>',
  // Three modular blocks (one solid, two stroked): matches `blocks` in Icon.astro.
  categories: '<rect x="1.2" y="1.2" width="5.6" height="5.6" fill="currentColor" stroke="none"/><path d="M10.2 2.2h3.6v3.6h-3.6z"/><path d="M2.2 10.2h11.6v3.6H2.2z"/>',
  // A ballot box with a ballot that goes in, with a check mark on it: the count of the votes.
  results: '<path d="M4.5 8V2h7v6"/><path d="m6.3 5 1.4 1.4L10 4"/><path d="M1.5 8h13v6.5h-13z"/><path d="M6 11h4"/>',
  // A circle with an «i»: the guide.
  guide: '<circle cx="8" cy="8" r="6"/><rect x="6.9" y="4.3" width="2.2" height="2.2" fill="currentColor" stroke="none"/><path d="M8 8.2v3.5"/>',
  // Two speech bubbles that face each other.
  debates: '<path d="M2 2h8.5v5.5H5.5L3 9.5v-2H2z"/><path d="M12 6.5h2V12h-1.5v2L10 12H7"/>',
  // A box with a check mark: a test.
  tests: '<path d="M10 2H2v12h12V8.5"/><path d="m5.5 7.8 2.5 2.5L14 3.5"/>',
  // A box with a tick: a vote in the Congress plenary.
  votes: '<rect x="2" y="2" width="12" height="12"/><path d="m4.8 8.2 2.2 2.2 4.2-4.6"/>',
  // A hemicycle: the Congress legislatures.
  hemicycle: '<path d="M1.5 13a6.5 6.5 0 0 1 13 0z"/><path d="M5 13a3 3 0 0 1 6 0"/>',
  /** A box of files: the archive of the past elections. */
  archive: '<rect x="1.5" y="2.5" width="13" height="3.5"/><path d="M2.5 6v7.5h11V6M6 9h4"/>',
  search: '<circle cx="6.5" cy="6.5" r="4.5"/><path d="m10 10 4.5 4.5"/>',
} as const;
