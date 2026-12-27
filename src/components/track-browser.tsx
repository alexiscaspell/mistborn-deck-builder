"use client";

import { useMemo, useState } from "react";
import { CreditsCard, DominanceCard, RulesCard } from "@/components/dominance-card";
import { Button } from "@/components/ui/button";
import { tracks } from "@/lib/tracks";

export function TrackBrowser() {
  const [selectedId, setSelectedId] = useState(tracks[0]?.id ?? "");
  const [panel, setPanel] = useState<"track" | "rules" | "credits">("track");

  const selected = useMemo(
    () => tracks.find((track) => track.id === selectedId) ?? tracks[0],
    [selectedId],
  );

  if (!selected) {
    return (
      <p className="empty-state">No hay pistas de Dominancia cargadas. Recarga la página.</p>
    );
  }

  return (
    <div className="browser">
      <div className="track-picker" role="tablist" aria-label="Pistas de Dominancia">
        {tracks.map((track) => {
          const active = track.id === selected.id && panel === "track";
          return (
            <button
              key={track.id}
              type="button"
              role="tab"
              aria-selected={active}
              className={`track-chip ${active ? "is-active" : ""}`}
              onClick={() => {
                setSelectedId(track.id);
                setPanel("track");
              }}
            >
              <span>{track.name}</span>
              <small>{track.level}</small>
            </button>
          );
        })}
        <button
          type="button"
          role="tab"
          aria-selected={panel === "rules"}
          className={`track-chip ${panel === "rules" ? "is-active" : ""}`}
          onClick={() => setPanel("rules")}
        >
          <span>Reglas</span>
          <small>Hoja</small>
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={panel === "credits"}
          className={`track-chip ${panel === "credits" ? "is-active" : ""}`}
          onClick={() => setPanel("credits")}
        >
          <span>Créditos</span>
          <small>Hoja</small>
        </button>
      </div>

      {panel === "rules" ? (
        <div className="card-pair single">
          <RulesCard />
        </div>
      ) : panel === "credits" ? (
        <div className="card-pair single">
          <CreditsCard />
        </div>
      ) : (
        <>
          <p className="track-summary">
            <strong>{selected.name}.</strong> {selected.summary} En la hoja original figura como{" "}
            {selected.original}.
          </p>
          <div className="card-pair">
            <DominanceCard track={selected} side="front" />
            <DominanceCard track={selected} side="back" />
          </div>
        </>
      )}

      <div className="browser-actions no-print">
        <Button size="lg" render={<a href="/imprimir/" />} nativeButton={false}>
          Preparar impresión
        </Button>
        <Button
          size="lg"
          variant="outline"
          render={<a href="/pistas-dominancia-es.pdf" download />}
          nativeButton={false}
        >
          Descargar PDF
        </Button>
      </div>
    </div>
  );
}
