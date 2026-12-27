import type { Track } from "@/lib/tracks";

type Side = "front" | "back";

function spokenEffect(text: string) {
  return text.replace(/\{(\d+|daño)\}/g, (_, token: string) =>
    token === "daño" ? "daño" : `${token} de daño`,
  );
}

function cardTranscript(track: Track, side: Side) {
  const rows = side === "front" ? track.front : track.back;
  return rows.map((row) => {
    const marker = row.x !== undefined ? `X=${row.x}. ` : "";
    return `${marker}${spokenEffect(row.text)}`;
  });
}

export function IllustratedCard({
  src,
  alt,
  lines,
}: {
  src: string;
  alt: string;
  lines?: string[];
}) {
  return (
    <figure className="illustrated-card">
      {/* Static card export; a plain image keeps the printed 63 × 88 mm size exact. */}
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={src} alt={alt} width={746} height={1046} />
      {lines && lines.length > 0 ? (
        <figcaption className="sr-only">
          <ol>
            {lines.map((line, index) => (
              <li key={`${index}-${line}`}>{line}</li>
            ))}
          </ol>
        </figcaption>
      ) : null}
    </figure>
  );
}

export function DominanceCard({ track, side }: { track: Track; side: Side }) {
  const face = side === "front" ? "anverso" : "reverso";
  return (
    <IllustratedCard
      src={`/cartas/${track.id}-${side}.png`}
      alt={`${track.name}, ${face}`}
      lines={cardTranscript(track, side)}
    />
  );
}

export function RulesCard() {
  return (
    <IllustratedCard
      src="/cartas/reglas.png"
      alt="Reglas de las pistas de Dominancia"
      lines={[
        "Sustituye la pista de Dominancia por cualquiera de estas pistas. El mazo de Adversarios y Edictos del Lord Legislador no cambia.",
        "Reglas cooperativas opcionales para 3-4 jugadores: el mazo del Lord Legislador se recorre dos veces, la curación se puede repartir y el cubo de entrenamiento empieza en el tercer espacio.",
      ]}
    />
  );
}

export function CreditsCard() {
  return (
    <IllustratedCard
      src="/cartas/creditos.png"
      alt="Créditos de la expansión"
    />
  );
}
