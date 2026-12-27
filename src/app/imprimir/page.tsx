import Link from "next/link";
import { CreditsCard, DominanceCard, RulesCard } from "@/components/dominance-card";
import { PrintButton } from "@/components/print-button";
import { tracks } from "@/lib/tracks";

export default function PrintPage() {
  return (
    <main className="print-page">
      <header className="print-toolbar no-print">
        <div>
          <p className="eyebrow">Impresión</p>
          <h1>Hojas para recortar</h1>
          <p>
            Imprime en A4, a tamaño real (100 %) y en color. Cada carta mide 63 × 88 mm y conserva
            las ilustraciones de la hoja original. Anverso y reverso van juntos para pegarlos
            espalda con espalda. Para la hoja completa, con el mismo orden que el print-and-play,
            descarga el PDF.
          </p>
        </div>
        <div className="print-toolbar-actions">
          <PrintButton />
          <a className="text-link" href="/pistas-dominancia-es.pdf" download>
            Descargar PDF
          </a>
          <Link className="text-link" href="/">
            Volver a la mesa
          </Link>
        </div>
      </header>

      {tracks.map((track) => (
        <section key={track.id} className="print-sheet">
          <p className="sheet-label no-print">{track.name}</p>
          <div className="print-pair">
            <DominanceCard track={track} side="front" />
            <DominanceCard track={track} side="back" />
          </div>
        </section>
      ))}

      <section className="print-sheet">
        <p className="sheet-label no-print">Reglas y créditos</p>
        <div className="print-pair">
          <RulesCard />
          <CreditsCard />
        </div>
      </section>
    </main>
  );
}
