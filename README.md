# Gegenlichtblende mit Steckdeckel für TTArtisan 25 mm F2 (APS-C)

3D-druckbare, **flache rechteckige Gegenlichtblende** für das kleine manuelle Pancake-Objektiv
TTArtisan 25 mm F2 (APS-C, Filtergewinde **43 mm**), dazu ein **Steckdeckel** für die Blende und ein
**runder Steckdeckel** für den Gewindering.

Von Stefan J. Kaiser DM5CQ / OE8KKS · Generator mit Unterstützung von Claude (Anthropic)

![Vorschau](bilder/vorschau.png)

## Das Prinzip

Eine rechteckige Blende zum Einschrauben steht fast nie gerade – wo das Gewinde stoppt, ist Zufall.
Deshalb besteht sie aus zwei Teilen:

1. Ein **Gewindering M43 × 0,75** wird ins Filtergewinde geschraubt und hat vorne einen glatten Bund (Ø 48 mm).
2. Die **Blende** wird auf diesen Bund gesteckt. Quetschrippen halten sie fest, trotzdem lässt sie sich
   drehen und exakt waagerecht ausrichten.

## Dateien

Ordner [`stl`](stl), alle Teile liegen bereits in **Druckorientierung**:

| Datei | Funktion | Maße |
|---|---|---|
| `TTArtisan25_1_Gewindering_M43.stl` | wird ins Filtergewinde geschraubt | Ø 48 × 6 mm |
| `TTArtisan25_2_Gegenlichtblende.stl` | wird auf den Gewindering gesteckt, drehbar | 56,0 × 52,8 × 13 mm |
| `TTArtisan25_3_Deckel.stl` | Steckdeckel für die Blende | 59,6 × 56,4 × 6,1 mm |
| `TTArtisan25_4_Deckel_rund_Gewindering.stl` | runder Steckdeckel für den Gewindering (ohne Blende) | Ø 52,8 × 4,2 mm |

Die Blende steht nur **13 mm** vor dem Filtergewinde. Öffnung innen: 52,8 × 49,6 mm.

## Optik

Die Innenform ist aus dem Bildwinkel berechnet: APS-C-Sensor 23,5 × 15,6 mm bei 25 mm Brennweite
(50,3° × 34,6°), plus 1° Reserve je Seite. Ausgangspunkt ist der Rand der Öffnung im Gewindering, der
engsten Stelle. Die abgerundeten Ecken folgen genau dieser Strahlengeometrie, deshalb sind auch die Bildecken frei.

![Schnitt](bilder/schnitt.png)

*Schnitt durch Gewindering (blau), Blende (schwarz) und Deckel (grün); rot gestrichelt = Bildfeldrand.*

**Vignettierungstest:** Fokus auf Unendlich, eine gleichmäßig helle Fläche (Himmel, weiße Wand) bei f/2
und bei f/11–16 fotografieren und mit einem Foto ohne Blende vergleichen. Dunkle, scharf begrenzte Ecken bei
f/16 bedeuten, dass die Blende ins Bild ragt. Dann `RESERVE_GRAD = 2` setzen oder `BLENDE_LAENGE` verkürzen.

## Drucken

- Matt-schwarzes **PLA oder PETG**, damit es innen nicht spiegelt.
- Gewindering mit **0,12 mm Schichthöhe** – die Steigung von 0,75 mm ist sehr fein. Blende und Deckel gehen mit 0,2 mm.
- Kein Stützmaterial nötig.
- **Elefantenfuß-Kompensation** im Slicer einschalten (ca. 0,1–0,2 mm), sonst klemmen die Steckverbindungen.
- Zuerst den Gewindering drucken (ca. 15 min) und die Passung im Objektiv testen.

## Eigene Anpassungen

Der Generator `gegenlichtblende_ttartisan25.py` braucht nur Python 3 und **numpy**. Parameter oben in der
Datei ändern und im gewünschten Ausgabeordner aufrufen:

```bash
cd stl
python3 ../gegenlichtblende_ttartisan25.py
```

| Parameter | Standard | Bedeutung |
|---|---|---|
| `GEW_SPIEL` | 0,15 mm | radiales Gewindespiel; zu stramm → 0,2, wackelig → 0,1 |
| `RIPPE_H` | 0,35 mm | Quetschrippen Blende/Bund (Klemmung = `RIPPE_H` − `SITZ_SPIEL`) |
| `DECKEL_RIPPE_H` | 0,30 mm | Quetschrippen des rechteckigen Deckels |
| `RUND_RIPPE_H` | 0,30 mm | Quetschrippen des runden Deckels |
| `BLENDE_LAENGE` | 10 mm | Länge der Blende ab Bund; länger = mehr Schutz, aber größer |
| `RESERVE_GRAD` | 1° | Reserve zum Bildwinkel je Seite |
| `BUND_H` | 3 mm | Höhe des Bunds am Gewindering |
| `F_MM`, `SENSOR_B`, `SENSOR_H` | 25 / 23,5 / 15,6 mm | Brennweite und Sensorgröße – für andere Objektive mit 43-mm-Gewinde |

Die Deckel klemmen bewusst etwas leichter als die Blende auf dem Gewindering, damit beim Abziehen des Deckels
die Blende auf dem Objektiv bleibt.

## Lizenz

**CC BY-NC-SA 4.0** – siehe [`LICENSE.md`](LICENSE.md). Nachbauen und Verändern sind erlaubt, mit Namensnennung
„Stefan J. Kaiser DM5CQ / OE8KKS“. **Keine kommerzielle Nutzung** (kein Verkauf gedruckter Teile oder der Dateien).
Veränderte Fassungen nur unter derselben Lizenz weitergeben.

TTArtisan ist eine Marke ihres Inhabers. Dies ist ein privates Projekt ohne Verbindung zum Hersteller.

[![CC BY-NC-SA 4.0](https://img.shields.io/badge/Lizenz-CC%20BY--NC--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.de)
