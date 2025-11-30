# Automatisierte Analyse endlicher algebraischer Strukturen

Dieses Projekt liefert ein allgemeines Werkzeug zur **vollautomatischen Untersuchung endlicher algebraischer Strukturen**.  
Insbesondere wird getestet, ob eine gegebene Struktur die **Eigenschaften einer abelschen Gruppe** erfüllt.

Der Python-Code generiert:
- vollständige Wahrheitstabellen  
- Analyse aller Gruppenaxiome  
- Ergebnisse als **LaTeX-Dateien** (`.tex`)  
- reproduzierbare Ausgaben im Ordner `analysis/`  

---

## 🚀 Funktion des Programms

Die Datei **`test-finite-abelian.py`** führt automatisch folgende Schritte durch:

1. Nimmt eine beliebige Menge S  
2. Wendet beliebige Operationen darauf an  
3. Testet automatisch die fünf Gruppenaxiome:
   - Abgeschlossenheit  
   - Assoziativität  
   - Kommutativität  
   - Existenz eines neutralen Elements  
   - Existenz inverser Elemente  
4. Erzeugt **Wahrheitstabellen** und **Eigenschaftstabellen** (als `.tex`)
5. Speichert die Ergebnisse strukturiert im Ordner **`analysis/`**

---

## 📁 Ordnerstruktur

```text
.
├── test_finite_abelian.py   # Hauptprogramm
├── requirements.txt         # Dependencies
├── analysis/                # Automatisch generierte Ergebnisse
│   ├── and.tex
│   ├── or.tex
│   └── xor.tex
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the repository and enter the directory
```bash
git clone <REPO_URL>
cd <REPO_NAME>
```

### 2. Virtuelle Umgebung erstellen (empfohlen)
```bash
python -m venv .venv
# aktivieren:
# macOS / Linux:
source .venv/bin/activate

# Windows (PowerShell):
.\.venv\Scripts\activate
```

### 3. Dependencies installieren
```bash
pip install -r requirements.txt
```

### 4. Programm starten
```bash
python test_finite_abelian.py
```
Nach der Ausführung entsteht automatisch der Ordner:
```bash
analysis/
```

## 🧩 Eigene Strukturen testen

Im Script existiert die Klasse:
```python
@dataclass
class AlgebraischeStruktur:
    _set: Set[T]
    _ops: List[Callable[[T,T], Any]]
```
Du kannst beliebige Instanzen von ihr kreieren und in folgender Liste speichern:
```python
# Hier ist eine list von algebraischen Strukturen, für die wir testen:
# Das _set ist bei allen Binäroperatoren gleich:
_set: Set[int] = {0, 1}
# Hier werden eine Liste an verschiedenen _ops initialisiert
_ops_list: List[Callable[[int, int], Any]] = [[operator.and_], [operator.or_], [operator.xor]]
# Für jeden jede _ops in _ops_list:
algebraischeStrukturen: List[AlgebraischeStruktur[int]] = [AlgebraischeStruktur(_set, _ops) for _ops in _ops_list]
```

Damit kannst du beliebige endliche algebraische Strukturen untersuchen.

## 📄 Lizenz
Dieses Projekt darf für Lehre, Studium oder Forschung frei verwendet und erweitert werden.



