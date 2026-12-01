# LoanCalcRD — Web + Mobile · tráiler 9:16

Tráiler promocional de 10 segundos (1080 × 1920, 30 fps, H.264 + AAC). Es un proyecto independiente: no toca `calculadora-prestamos/`, `backend/`, `mobile/` ni los flujos de CI/CD.

| Archivo | Qué es |
|---|---|
| `src/trailer.html` | El tráiler como página: `window.renderAt(t)` dibuja el fotograma exacto del segundo `t` (sin reloj ni azar real). Abre `src/trailer.html?t=5.2` para ver un instante. |
| `scripts/capture-web.cjs` | Captura las pantallas **reales** de LoanCalcRD Web (inicio, calculadora con 500,000 / 18 % / 36 meses, resultados). |
| `scripts/music.py` | Sintetiza la música original (NumPy/SciPy) en `build/music.wav`. |
| `scripts/render.cjs` | Captura los 300 fotogramas con Playwright y codifica una escena MP4 por compás. |
| `scripts/assemble.sh` | Une escenas, mezcla la música (y la locución si existe), normaliza a −14 LUFS y escribe el MP4 final. |
| `assets/` | Logotipo e isotipo oficiales (copiados de `calculadora-prestamos/public/assets/img/`) y capturas web. |
| `output/` | `LoanCalcRD-Web-Mobile-Trailer-9x16.mp4` (no se versiona). |

## Volver a renderizar

Requisitos: Node 22, Python 3 con NumPy y SciPy, FFmpeg con libx264, la fuente Inter instalada (licencia SIL OFL) y las dependencias de `calculadora-prestamos/` instaladas (`npm ci`), porque se reutiliza su Playwright.

```bash
# desde la raíz del repositorio
cd calculadora-prestamos && npm ci && cd ..
# Capturas reales desde el sitio publicado (o desde un build local servido con fallback SPA,
# por ejemplo: npx serve -s calculadora-prestamos/dist/calculadora-prestamos/browser -l 4510)
node trailer/scripts/capture-web.cjs https://loancalcrd.pages.dev trailer/assets/captures

cd trailer
python3 scripts/music.py build/music.wav
node scripts/render.cjs frames 1.5 3.4 7.3 9.2   # opcional: fotogramas de prueba en build/frames/
node scripts/render.cjs video                    # escenas en build/scenes/ (≈1.5 min)
node scripts/render.cjs video 3                  # o solo la escena 3 tras un cambio
bash scripts/assemble.sh                         # output/LoanCalcRD-Web-Mobile-Trailer-9x16.mp4
```

En PowerShell los mismos comandos funcionan con `node` y `python`; `assemble.sh` necesita Git Bash o WSL (o ejecutar sus tres llamadas a `ffmpeg` a mano).

## Guion y tiempos (un compás de 120 BPM = una escena)

| Tiempo | Escena | Texto en pantalla |
|---|---|---|
| 0:00–0:02 | Partículas y estelas turquesa, destello, logotipo oficial, portátil con LoanCalcRD Web | LA CLARIDAD FINANCIERA EVOLUCIONA |
| 0:02–0:04 | La cámara entra en la pantalla: calculadora (500,000 · 18 % · 36 meses) y resultados con la cuota RD$ 18,076.20 resaltada | LOANCALCRD WEB · loancalcrd.pages.dev |
| 0:04–0:06 | Ráfaga de partículas, portal turquesa, el teléfono emerge: formulario, pulsación, cuota y primeras 6 cuotas | LOANCALCRD MOBILE · POWERED BY ANGULAR NATIVE · PROTOTIPO EXPERIMENTAL · M0 |
| 0:06–0:08 | Plano abierto: portátil a la izquierda, teléfono a la derecha y adelantado, suelo reflectante y haces de energía | UNA MISMA VISIÓN. DOS EXPERIENCIAS. |
| 0:08–0:10 | Impacto, logotipo, plano heroico y fundido | WEB + MOBILE · Tus finanzas, en tus manos. · WEB DISPONIBLE · MOBILE EN DESARROLLO |

## Locución (pendiente)

Texto: «LoanCalcRD evoluciona. De tu computadora… a tus manos.» (≈ 3.5 s, voz masculina, español latinoamericano). Grábala o genérala como WAV mono o estéreo de 48 kHz, colócala en `assets/voice/narration.wav` y ejecuta de nuevo `bash scripts/assemble.sh`: empieza en 0:01, la música se atenúa bajo la voz y el vídeo no se vuelve a renderizar.

## Recursos y licencias

| Recurso | Origen | Licencia |
|---|---|---|
| Música y efectos | Sintetizados en `scripts/music.py`, sin muestras externas | Obra original del proyecto (misma licencia que el repositorio) |
| Logotipo e isotipo LoanCalcRD | `calculadora-prestamos/public/assets/img/` | Propiedad del proyecto |
| Capturas web | LoanCalcRD Web (commit `cc747a9`), capturadas con `capture-web.cjs` | Propiedad del proyecto |
| Pantalla móvil | Recreada en HTML con los textos, colores y medidas de `mobile/src/app/app.ts` (PR #97) y la misma fórmula y formato de `mobile/src/app/finance/loan.ts` | Propiedad del proyecto |
| Fuente Inter / Inter Display | Instalada en el sistema | SIL Open Font License 1.1 |
| Portátil, teléfono, partículas, portal | Dibujados con CSS, SVG y Canvas en `trailer.html` | Propiedad del proyecto |

## Limitaciones

- **Sin locución**: no hay un motor de voz disponible en el entorno de producción (ver «Locución»).
- **Pantalla móvil recreada, no capturada**: el prototipo Angular Native + Expo no puede ejecutarse aquí (no hay emulador Android ni iOS). El tráiler lo indica en pantalla («Vista móvil recreada del código del prototipo M0»). Para usar una captura real, sustituye el bloque `.app` del teléfono por una imagen tomada en Expo Go.
- **Imagen promocional de referencia**: no llegó adjunta; la composición final se construyó a partir del guion.
- La cifra mostrada es un ejemplo ilustrativo, no una oferta bancaria; la app móvil se presenta como prototipo en desarrollo, sin referencias a tiendas de aplicaciones.
