# Pistas de Dominancia en español

Traducción no oficial de las cartas de Dominancia del Lord Legislador de la expansión print-and-play de **Nacidos de la Bruma** (Mistborn: The Deckbuilding Game).

Incluye las seis pistas —Introducción, Estándar A, Estándar B, Difícil A, Difícil B y Extremo— más las cartas de reglas y créditos. El diseño, las ilustraciones, los iconos de daño y las marcas X= son los de la hoja original. El texto de juego está en español. El mazo de Adversarios y Edictos no cambia.

## Cómo usarlo

1. Abre la app y elige una pista para leer el anverso y el reverso.
2. Descarga `public/pistas-dominancia-es.pdf` para imprimir las dos hojas completas.
3. Imprime en A4, a tamaño real (100 %) y en color. Cada carta mide 63 × 88 mm.
4. Para una imprenta de cartas, descarga `public/cartas-imprenta-300ppp.zip`. Cada cara va a 300 ppp, con 3 mm de sangrado, y el corte final sigue siendo 63 × 88 mm. Las pistas se imprimen a doble cara. Reglas y créditos no tienen reverso en la hoja original.

La terminología sigue la edición española: avivar, refrescar, Aliado, Adversario, Financiación y Dominancia. Las fichas de boxings conservan ese nombre.

## Publicación

El sitio se publica en [https://mistborn-deck.toast.com.ar](https://mistborn-deck.toast.com.ar) con GitHub Pages. Cada push a `main` dispara el workflow `.github/workflows/deploy.yml`.

Configuración única:

1. En el repositorio, **Settings → Pages → Source**: GitHub Actions.
2. En **Custom domain**, guarda `mistborn-deck.toast.com.ar`.
3. En Cloudflare, crea un registro `CNAME` con nombre `mistborn-deck` que apunte a `alexiscaspell.github.io`. Deja el proxy en **DNS only** hasta que GitHub emita el certificado HTTPS.
4. Cuando el dominio quede verificado, activa **Enforce HTTPS**.

## Desarrollo local

```bash
npm install
npm run dev
```

Con Docker:

```bash
docker compose up --build
```

El sitio queda en [http://localhost:3000](http://localhost:3000).

El servidor de desarrollo usa el puerto que indiques, por ejemplo:

```bash
npx next dev -H 127.0.0.1 -p 43147
```

Para regenerar el PDF y las imágenes de cada carta a partir de la hoja oficial:

```bash
python3 scripts/translate_pdf.py
```

Hace falta PyMuPDF y las fuentes Noto Serif.

Para regenerar las caras de imprenta a partir del PDF ya traducido:

```bash
python3 scripts/export_print.py
```

Hace falta PyMuPDF y NumPy. El script escribe el zip y, en `public/imprenta/`, las caras sueltas. Esa carpeta no se versiona.

## Aviso

Esta es una ayuda de juego no oficial, pensada para uso personal con una copia propia. Nacidos de la Bruma, Mistborn y el material original pertenecen a Brotherwise Games y Dragonsteel Entertainment.
