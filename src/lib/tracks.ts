import data from "./tracks.json";

export type DominanceRow = {
  x?: number;
  text: string;
};

export type Track = {
  id: string;
  name: string;
  original: string;
  faceTitle: string;
  level: string;
  summary: string;
  front: DominanceRow[];
  back: DominanceRow[];
};

export const tracks = data.tracks as Track[];

export function getTrack(id: string): Track | undefined {
  return tracks.find((track) => track.id === id);
}
