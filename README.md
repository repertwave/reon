# REON 1.0 – Repertwave Epoch Observation Network

REON erkennt aus dem HTML einer Webseite, ob sie **veraltet wirkt** oder **modern wirkt**, so wie
man sie auf einem Bildschirmfoto einschätzen würde. Kein Browser, kein Bildschirmfoto, kein
Netzwerk: eine HTML-Datei rein, ein Urteil raus, in wenigen Millisekunden.

```
$ reon examples/old.html
outdated  (outdated 87%, modern 0%)
  - subpages as .htm files
  - fixed widths in HTML
  - spacing built with &nbsp;

$ reon examples/modern.html
modern  (outdated 0%, modern 97%)
  - modern app build (Vite)
  - built for mobile
  - HTML5
```

Beide Beispielseiten sind erfunden. Die Ausgabe ist auf Englisch (`outdated` = veraltet).

## Wie gut es funktioniert

Gemessen an 140 Webseiten deutscher Betriebe, die REON vorher nie gesehen hat. Jede wurde blind
anhand eines Bildschirmfotos bewertet (*veraltet*, *in Ordnung* oder *modern*), ohne das Urteil
des Modells zu kennen. Bewertet hat ein KI-Prüfer, siehe unten.

| Urteil | Schwelle | Richtig in der blinden Prüfung | Kreuzprüfung (1.014 Urteile) |
|---|---|---|---|
| wirkt veraltet | 0,6 | **34 von 37 (92 %)** | 90 % Präzision, 36 % Trefferquote |
| wirkt modern | 0,8 | **36 von 39 (92 %)** | 89 % Präzision, 31 % Trefferquote |

Bitte die Zahlen mit ihren Grenzen lesen:

- **REON soll richtig liegen, nicht vollständig sein.** Es urteilt nur, wenn es sich ziemlich
  sicher ist. Die meisten Seiten bekommen *kein sicheres Urteil*. Es findet etwa ein Drittel der
  Seiten, die veraltet wirken, und einen kleineren Teil der modernen.
- **Ein KI-Prüfer, kein Mensch.** Alle Urteile über die Bildschirmfotos, auch die der Prüfmenge,
  stammen von einem einzigen Prüfer: einem KI-Sprachmodell mit Bildverständnis, das nach
  schriftlichen Regeln geurteilt hat. Menschen können anders urteilen; Geschmack ist verschieden.
  Eine Prüfung mit mehreren Menschen steht noch aus.
- **Kleine Prüfmenge.** Bei 37 und 39 Treffern kann die wahre Präzision zwischen etwa 80 % und
  97 % liegen.
- **Deutsche Webseiten kleiner Betriebe.** Darauf gelernt und geprüft. Andere Länder und andere
  Arten von Seiten (große Marken, Web-Apps) können anders ausfallen.
- **Die Schwellen standen fest, bevor die Prüfmenge angesehen wurde** (aus der Kreuzprüfung).

Ein drittes Urteil, *wirkt KI-gemacht*, schaffte nur 72 bis 80 % und ist **nicht** enthalten.

## Was es ist

REON 1.0 ist bewusst klein: eine logistische Regression über 347 Merkmale des HTML (Tabellen als
Seitenraster, `<font>`-Tags, Copyright-Jahr, Ansicht fürs Handy, CSS-Variablen, moderne
Bildformate, Baukästen, Schriften …). Gelernt hat es aus zwei Quellen:

1. **1.014 Urteile eines KI-Prüfers** über Bildschirmfotos (veraltet / in Ordnung / modern),
   nach schriftlichen Regeln.
2. **2.487 Urteile eines Bildmodells**, des *Lehrers*: OpenCLIP-ViT-L/14-Vektoren von
   Bildschirmfotos mit einer logistischen Regression darauf, gelernt an denselben Urteilen.

Der Lehrer sieht die Seite, REON liest nur den Code. Genau das macht REON schnell genug für
Millionen Seiten. Lehrer, Bildschirmfotos und die bewerteten Webseiten sind nicht veröffentlicht.

## Installieren und nutzen

```bash
pip install git+https://github.com/repertwave/reon
reon seite.html                       # eine gespeicherte HTML-Datei
curl -s https://example.org | reon -  # über die Standardeingabe
reon --url https://example.org        # ruft genau eine Seite ab
reon seite.html --json                # für Programme
```

```python
from reon import assess
assess(html)
# {'verdict': 'outdated', 'probabilities': {'outdated': 0.87, 'modern': 0.0},
#  'reasons': [...], 'model': 'REON 1.0'}
```

Ruf nur Seiten ab, die du abrufen darfst, und beachte die `robots.txt`. REON selbst ruft nichts
von sich aus ab.

## Daten und Datenschutz

Die Modelldatei (`reon/reon-1.0.json`) enthält nur Gewichte für benannte technische Merkmale wie
`has_table` oder `ff_verdana`. Sie enthält keine Domains, keine Firmen- oder Personennamen und
keinen Text von Webseiten. Merkmale mit Ziffern (Versionen, Jahreszahlen) und seltene Merkmale
(auf weniger als 1 % der Lernseiten) wurden vor dem Lernen entfernt.

## Lizenz

Code und Gewichte: [CC BY-NC 4.0](LICENSE). Frei für eigene Zwecke, Forschung und den eigenen,
nicht-kommerziellen Arbeitsablauf, mit Nennung „REON von Repertwave“. Für kommerzielle Nutzung
bitte fragen: repertwave.de.

## Über Repertwave

REON stammt von [Repertwave](https://repertwave.de). Repertwave wertet Webseiten deutscher
Betriebe für Webagenturen und Freelancer aus. Dort markiert dasselbe Modell Seiten als
„Wirkt veraltet“ oder „Wirkt modern“, und man kann danach filtern. Modell auf Hugging Face:
[repertwave/reon-1.0](https://huggingface.co/repertwave/reon-1.0).

### In English

REON tells from a page's HTML whether a website looks outdated or modern. On 140 unseen, blindly
judged German business websites it was right in 34 of 37 "outdated" and 36 of 39 "modern" calls.
It only answers when it is confident. All screenshot judgments come from one AI rater (a
vision-language model following written rules), not from humans. Free for non-commercial use (CC BY-NC 4.0). Full English
model card: [huggingface.co/repertwave/reon-1.0](https://huggingface.co/repertwave/reon-1.0).
