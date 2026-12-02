/**
 * The plan of the room of a chamber (a council or a regional parliament): where each seat is, from a plan drawn
 * on Wikimedia Commons. The seats are dots in a box of `ancho` by `alto`; `elegido` and `actual` say the party of
 * each seat, in the same order. `""` is an empty chair. The data is in `src/data/2027/<tipo>/salones.json` (autonomicas, municipales).
 */
export interface RoomPlan {
  /** The page of the plan, as the source. */
  fuente: string;
  ancho: number;
  alto: number;
  /** The radius of a seat. */
  radio: number;
  /** Where the total goes, when the plan has a clear middle. */
  centro?: [x: number, y: number];
  /** The index of the seat of the president, or `null`. */
  presidencia: number | null;
  asientos: [x: number, y: number][];
  /** The acronym of the party of each seat after the election of 2023. */
  elegido: string[];
  /** The same after the changes of the term, when the council has them. */
  actual?: string[];
}

/** The seats of a room for the browser: only what the drawing needs. */
export const roomForDrawing = (room: RoomPlan, parties: string[]) => ({
  w: room.ancho,
  h: room.alto,
  r: room.radio,
  c: room.centro ?? null,
  chair: room.presidencia,
  seats: room.asientos.map(([x, y], index) => [x, y, parties[index] ?? ''] as [number, number, string]),
});
