# MELAG für Home Assistant (inoffiziell)

**Inoffiziell.** Diese Integration wird nicht von MELAG hergestellt, vertrieben oder unterstützt und steht in keiner Verbindung zu MELAG. MELAG und die Modellnamen sind Marken ihrer Inhaber. Sie werden nur genannt, damit erkennbar ist, mit welchen Geräten die Integration spricht. Das Symbol ist kein MELAG-Logo und enthält keinen Markennamen.

Lokale Integration für die Webinterfaces von MELAG-Reinigungs- und Sterilisationsgeräten. Home Assistant liest die Seiten aus, die das Gerät selbst ausliefert. Es wird nichts am Gerät geändert und kein Programm gestartet.

Entwickelt für Geräte, die sich als **MELAtherm 10-DTA** und **Vacuklav 40-B** melden. Andere MELAG-Geräte mit demselben Webserver können funktionieren, sind aber nicht geprüft.

Home Assistant 2026.1 oder neuer.

## Installation über HACS

HACS ist der Weg, die Integration aus dem Home-Assistant-Katalog zu holen.

1. HACS öffnen, **Integrationen**, oben rechts das Menü (drei Punkte), **Benutzerdefinierte Repositories**.
2. Repository-URL `https://github.com/frest-de/ha-melag` eintragen, Kategorie **Integration**, hinzufügen.
3. Nach **MELAG** suchen und herunterladen.
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen → MELAG**.

Beim ersten Download lädt Home Assistant die Integration ohne Neustart. Ein späteres Update lädt den neuen Code selbst und entfernt den Hinweis „Neustart erforderlich“. Einmalig, beim ersten Update auf diese Funktion, bleibt der Hinweis stehen: der bisher laufende Code kann sich noch nicht selbst ersetzen. Danach reicht ein Aktualisieren im Marketplace. Die Karte im Browser lädt neue Darstellung nach einem Neuladen der Seite.

Jedes Gerät einmal hinzufügen. Als Host die IP-Adresse eintragen, die auch im Browser funktioniert. Port ist normalerweise 80. Eine feste DHCP-Reservierung verhindert, dass sich die Adresse ändert. Wenn sie sich trotzdem ändert, die Integration öffnen und **Neu konfigurieren** wählen. Die Seriennummer bleibt die eindeutige Kennung.

Unter den Optionen lässt sich das Abfrageintervall zwischen 10 und 300 Sekunden einstellen. Voreinstellung sind 15 Sekunden.

## Dashboard-Karten

Im Dialog **Karte hinzufügen** gibt es zwei Karten. Fehlen sie, die Seite im Browser neu laden.

**MELAG-Gerät** zeigt Name, Status und wählbare Messwerte, im Aufbau einer Mushroom-Karte. **MELAG-Fortschritt** zeigt zusätzlich den Balken und die voraussichtliche Fertigstellungszeit als Uhrzeit.

Im Editor lassen sich Name, Symbol oder Icon, Farbe, Ausrichtung, die Zeilen, die Messwerte, der Balken, die Uhrzeit und die Aktionen beim Tippen einstellen. Die Entität kann ein beliebiger Sensor des Geräts sein. Die Karte findet die übrigen Werte desselben Geräts selbst.

Der Balken erscheint, während ein Programm läuft. Eine Prozentzahl gibt es erst, wenn die Restzeit in diesem Lauf kleiner wird: die größte gesehene Restzeit gilt dann als Programmdauer. Ein Programm, das schon lief, bevor Home Assistant die Seite das erste Mal gelesen hat, bleibt ohne Prozent, bis der Zähler sich bewegt. Meldet das Gerät keine Restzeit, läuft der Balken ohne Zahl. Die Uhrzeit ist der Zeitpunkt, zu dem die aktuelle Restzeit abläuft. Im Stillstand sind Balken und Uhrzeit ausgeblendet.

```yaml
type: custom:melag-device-card
entity: sensor.vacuklav_40_b_status
```

```yaml
type: custom:melag-progress-card
entity: sensor.vacuklav_40_b_status
show_eta: true
```

Die Entitäts-ID hängt vom Gerätenamen ab. Im visuellen Editor den Sensor aus der Liste wählen.

## Was ausgelesen wird

Beide Geräte:

- Status (Bereit, Programm läuft, erfolgreich beendet, Warnung, Störung, abgebrochen, Tür offen)
- Meldungstext und Warncode, zum Beispiel `W100`
- Programmfortschritt, sobald die Restzeit während des Laufs sinkt
- Programm
- Tagescharge, Gesamtchargen, erfolgreiche Chargen
- Wartungszähler und Wartungsdatum
- Kammertemperatur
- Betriebsspannung und Stromaufnahme
- Belegung des Protokollspeichers

Vacuklav zusätzlich: Kammerdruck, Leitwert, die Temperaturen TKP, TMA und TKW, Luftdruck, Spülwerte, Einschalt- und Prozesszeit, Plateauzeit.

MELAtherm zusätzlich: A0-Wert, Leitwert von Pumpensumpf und Wasserzulauf, Protokoll- und Trocknungstemperatur, Spül- und Niveaudruck, Flottenmenge, Laufzeit, Restzeit, Haltezeit und Teilzyklus, Netzfrequenz. Stehen Laufzeit und Restzeit zusammen auf der Seite, ergibt sich der Fortschritt daraus.

`Programm läuft` und `Hinweis` sind binäre Sensoren. Hinweis ist an bei Warnung, Störung oder Abbruch.

Diagnose-Sensoren stehen auf der Geräteseite unter Diagnose. Die Status-Entität trägt Softwarestände und noch nicht zugeordnete Tabellenzeilen als Attribute. Ein unbekannter Seitenmarker (`page_marker`) erscheint dort und einmal im Protokoll, sobald ein Programm läuft, dessen HTML-Vorlage noch nicht gesehen wurde. Die Diagnosedaten enthalten weder Adresse noch Seriennummer.

Das Wartungsdatum ist das Datum, das das Gerät anzeigt. Es ist ein Datumssensor: Home Assistant und die Karten zeigen es im Format der eingestellten Sprache, auf Deutsch also zum Beispiel `01.06.2024`. Ist das Feld am Gerät leer oder unlesbar, ist der Sensor unbekannt. Die Integration leitet daraus kein eigenes Wartungsintervall ab. Auch die Software-Daten in den Attributen der Status-Entität stehen als ISO-Datum (`2024-06-01`) dort.

Messwerte auf den Karten werden wie in Home Assistant formatiert, also mit der eingestellten Nachkommastellenzahl, dem Dezimalzeichen der Sprache und der Einheit. Restzeit und Laufzeit sind normale Sensoren, keine Diagnose-Sensoren. Einschalt- und Prozesszeit zählen als steigende Summen (`total_increasing`). Nach dem Update auf 0.2.6 kann Home Assistant deshalb einmalig unter **Entwicklerwerkzeuge → Statistiken** eine Korrektur für diese beiden Sensoren anbieten.

## Abfrage und Stabilität

Pro Abfrage liest die Integration die Programmseite und die Statusseite gleichzeitig, beim MELAtherm zusätzlich die Ein-/Ausgabeseite. Es sind nie mehr als zwei Anfragen gleichzeitig an einem Gerät offen. Die Startseite mit Modell und Typ wird nur einmal pro Stunde gelesen. Jede Anfrage hat ein Zeitlimit von 10 Sekunden. Eine abgebrochene Verbindung wird einmal wiederholt.

Fällt nur die Status- oder Ein-/Ausgabeseite einmal aus, bleiben ihre letzten Werte bis zu fünf Minuten stehen. Fällt die Programmseite aus, ist das Gerät bis zur nächsten erfolgreichen Abfrage nicht verfügbar. So bleibt der Status nie auf einem alten Wert stehen.

Am Vacuklav gilt der Seitenmarker `PROGLAUF_ENDE` als beendetes Programm, auch wenn auf der Seite noch Text eines laufenden Programms steht.

## Grenzen

Die Geräte haben kein Login. Sie dürfen nicht aus dem Praxisnetz heraus erreichbar sein.

Gelesen wird nur. Start, Abbruch und Quittierung bleiben am Gerät.

Beide Geräte waren beim Erstellen der Integration nicht in einem laufenden Programm: der Vacuklav im Standby, der MELAtherm mit einer offenen Warnung. Laufende, beendete und gestörte Programme werden über den `STATE`-Kommentar der Seite und über die Schrift-IDs der Geräteoberfläche erkannt. Nach dem ersten echten Programmlauf den Attributwert `page_marker` der Status-Entität prüfen.

Die Schrift-IDs `#5040` bis `#5044` bedeuten am MELAtherm und am Vacuklav unterschiedliche Messwerte. Die Zuordnung hängt vom erkannten Gerätetyp ab.

## Entwicklung

Der Python-Stil folgt den [Home-Assistant-Regeln](https://developers.home-assistant.io/docs/development_guidelines): Ruff formatiert, Docstrings sind im Google-Stil, gemeinsame Konstanten liegen in `const.py`.

```bash
python -m unittest discover -s tests -v
python -m ruff format --check custom_components tests
python -m ruff check custom_components tests
```

Die Seiten in `tests/fixtures` sind kurze, erfundene Beispiele. Sie enthalten keine Messwerte aus einem Betrieb.
