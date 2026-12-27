import { TrackBrowser } from "@/components/track-browser";

export default function HomePage() {
  return (
    <main className="page-shell">
      <header className="hero">
        <p className="eyebrow">Nacidos de la Bruma · modo Lord Legislador</p>
        <h1>Pistas de Dominancia en español</h1>
        <p className="lede">
          Las seis cartas de la expansión, con las ilustraciones, los arcos de metal, los iconos de
          daño y las marcas X= de la hoja original. Solo cambia el texto: cada fila está en español
          y conserva el tamaño de 63 × 88 mm.
        </p>
        <dl className="glossary">
          <div>
            <dt>Avivar</dt>
            <dd>Voltear un metal, como en la edición de Devir.</dd>
          </div>
          <div>
            <dt>Refrescar</dt>
            <dd>Devolver un metal avivado a su cara normal.</dd>
          </div>
          <div>
            <dt>X</dt>
            <dd>El valor de Dominancia es el número más alto visible.</dd>
          </div>
          <div>
            <dt>Boxings</dt>
            <dd>Se mantiene el nombre de las fichas de la edición española.</dd>
          </div>
        </dl>
      </header>
      <TrackBrowser />
      <footer className="site-footer">
        <p>
          Traducción no oficial para uso personal con tu copia del juego. El texto sigue la hoja
          print-and-play publicada por Brotherwise Games. Nacidos de la Bruma y Mistborn son marcas
          de sus titulares.
        </p>
      </footer>
    </main>
  );
}
