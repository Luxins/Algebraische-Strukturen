import operator
from dataclasses import dataclass
from typing import List, Set, Callable, TypeVar, Generic, Any, Tuple
import itertools
import pandas as pd
from enum import Enum
import os


T = TypeVar('T')

# Werden hier in ein Enum gepackt, für Eindeutigkeit
class Eigenschaft(Enum):
    ABGESCHLOSSENHEIT = "Abgeschlossenheit"
    ASSOZIATIVITÄT    = "Assoziativität"
    KOMMUTATIVITÄT   = "Kommutativität"
    NEUTRALES        = "Neutrales"
    INVERSE          = "Inverse"

# Initialisierung der Eigenscaften
class   Status(Enum):
    UNBESTIMMT = "unbestimmt"
    FALSCH = "falsch"

# Unsere Datenstruktur für algebraische Strukturen
@dataclass
class AlgebraischeStruktur(Generic[T]):
    """_set ist Untermenge von T.
    T könnte z.B. integer sein und _set = {1, 2}"""
    _set: Set[T]
    # ops element _ops haben Any return type, weil Abgeschlossenheit erst nachgewiesen werden muss
    _ops: List[Callable[[T, T], Any]]

    def __post_init__(self):
        # 0. Algebraische Struktur hat mindestens eine Operation:
        assert len(self._ops) > 0, "Die algebraische Struktur braucht mindestens einen Operator"


# Dieses Programm soll die Gruppeneigenschaften + Kommutativität für jede endliche Gruppe testen können.

# Hier ist eine list von algebraischen Strukturen, für die wir testen:
# Das _set ist bei allen Binäroperatoren gleich:
_set: Set[int] = {0, 1}
# Hier werden eine Liste an verschiedenen _ops initialisiert
_ops_list: List[Callable[[int, int], Any]] = [[operator.and_], [operator.or_], [operator.xor]]
# Für jeden jede _ops in _ops_list:
algebraischeStrukturen: List[AlgebraischeStruktur[int]] = [AlgebraischeStruktur(_set, _ops) for _ops in _ops_list]

def generate_truth_table(S, op) -> list[tuple[int, int, int]]:
    """Berechne op(a, b) für alle all a,b in S × S."""
    return [(a, b, op(a, b)) for a, b in itertools.product(S, repeat=2)]

# <Eigenschaftsfunktionen>
# Alle Eigenschaftsfunktionen bekommen S (cart. Produkt) und op (die Operation)
# Sie generieren eine Liste (Reihen) von n-tuples (n Spalten), die Später in einer Tabelle angezeigt wird
# Namentlich testen wir folgende Eigenschaften:
#   - Abgeschlossenheit
#   - Assoziativität
#   - Kommutativität
#   - Neutrales
#   - Inverse

def checkAbgeschlossenheit(S_sq: List[Tuple[T, T]], op, set_, algebraischeEigenschaften):
    """Gibt Reihen mit 4 Spalten zurück"""
    ret: List[Tuple[int, int, Any, bool]] = []
    for a, b in S_sq:
        res = op(a, b)
        ret.append((a, b, op(a, b), op(a, b) in set_))
    return ret

def checkAssoziativität(S_cube: List[Tuple[T, T, T]], op, set_, algebraischeEigenschaften):
    """Gibt Reihen mit 6 Spalten zurück"""
    ret: List[Tuple[int, int, int, int, int, bool]] = []
    for a, b, c in S_cube:
        left_associative = op(op(a, b), c)
        right_associative = op(a, op(b, c))
        ret.append((a, b, c, left_associative, right_associative, left_associative == right_associative))
    return ret

def checkKommutativität(S_sq: List[T], op, set_, algebraischeEigenschaften):
    """Gibt Reihen mit 5 Spalten zurück"""
    ret: List[Tuple[int, int, int, int, bool]] = []
    for a, b in S_sq:
        in_order = op(a, b)
        switched = op(b, a)
        ret.append((a, b, in_order, switched, in_order == switched))
    return ret

def checkNeutrales(S: List[T], op, set_, algebraischeEigenschaften):
    "Gibt Reihen mit 4 Spalten zurück (Kandidat, Element a aus S, Linksidentität?, Rechtsidentität?)"
    ret: List[Tuple[int, int, bool, bool]] = []
    for e in S: # e ist unser Kandidat für das neutrale Element
        for a in S:
            left_identity = op(e, a)
            right_identity = op(a, e)
            ret.append((e, a, a == left_identity, a == right_identity))
    return ret

def checkInverses(S: List[T], op, set_, algebraischeEigenschaften):
    "Gibt Reihe mit 4 Spalten zurück (Kandidat, Element a aus S, linksinvers?, rechtsinvers??)"
    neutrales = algebraischeEigenschaften[Eigenschaft.NEUTRALES]
    assert neutrales is not Status.UNBESTIMMT, "Versucht inverses zu berechnen, obwohl kein neutrales existiert!"
    ret: List[Tuple[int, int, bool, bool]] = []
    for e in S: # Kandidat invers
        for b in S: # Zu irgendeinem b in S
            left_op = op(e, b)
            right_op = op(b, e)
            ret.append((e, b, left_op == neutrales, right_op == neutrales))
    return ret


# </Eigenschaftsfunktionen>

# <Output Logik>
# Hier wird nur das Ouput Format festgelegt, pandas, LaTex
def rows_to_dataframe(rows: List[tuple], column_names: List[str]) -> pd.DataFrame:
    """Konvertiert Ergebnis-Reihen in ein DataFrame mit column_names"""
    return pd.DataFrame(rows, columns=column_names)

# </Output Logik>

# <Table Analyser>
# Interpretation der (Pandas) Tabelle nach ihrer Kreation
# algebraischeEigenschaften (dict, 2 argument) wird in-place von Table-Analysern verändert

# Der Identity Table hat 4 Spalten (Kandidat, a aus S, linksidentität?: bool, rechtsidentität?: bool)
def neutralesAnalyser(identity_table: pd.DataFrame, algebraischeEigenschaften) -> None:
    # Die Kandidaten Spalte ist die erste Spalte
    candidates = identity_table.iloc[:, 0].unique()
    for candidate in candidates:
        # Select all rows that belong to the candidate:
        rows_of_candidate = identity_table[identity_table.iloc[:, 0] == candidate]
        # Agglomeration aller Einträge zum Kandidaten
        if all(rows_of_candidate.iloc[:,2]) and all(rows_of_candidate.iloc[:,3]):
            # Die Identät wurde gefunden; wir geben es zurück:
            algebraischeEigenschaften[Eigenschaft.NEUTRALES] = candidate
            return

# Der Kommutativ Table hat 5 Spalten (a, b, a * b, b * a, a * b == b + a)
def kommutativAnalyser(kommutativ_table: pd.DataFrame, algebraischeEigenschaften) -> None:
    algebraischeEigenschaften[Eigenschaft.KOMMUTATIVITÄT] = all(kommutativ_table.iloc[:,4])

# Der Abgeschlossenheit Table hat 4 Spalten (a, b, a * b, (a * b) Element von T?)
def abgeschlossenheitsAnalyser(abgeschlossenheit_table: pd.DataFrame, algebraischeEigenschaften):
    abgeschlossen = all(abgeschlossenheit_table.iloc[:,3])
    algebraischeEigenschaften[Eigenschaft.ABGESCHLOSSENHEIT] = abgeschlossen

# Der Assoziativitäts Table hat 6 Spalten (a, b, c, (a * b) * c, a * (b*c), (a * b) * c == a * (b * c) )
def assoziativitätsAnalyser(assoziativitäts_table: pd.DataFrame, algebraischeEigenschaften):
    assoziativ = all(assoziativitäts_table.iloc[:,5])
    algebraischeEigenschaften[Eigenschaft.ASSOZIATIVITÄT] = assoziativ

# Fügt der den algebraischen Eigenschaften ein Tuple hinzu
# tuple[0]: bool zeigt an ob JEDES Element in S ein inverses hat
# tuple[1]: dict zeigt die Zuordnung von Element zu dem jeweiligen Inversen
def inverseAnalyser(inverse_table: pd.DataFrame, algebraischeEigenschaften):
    """
    Für jedes e ∈ S suchen wir mindestens ein a ∈ S mit:
        e ⋆ a = id  UND  a ⋆ e = id
    Tabellenstruktur: (e, a, linksinvers? , rechtsinvers?)
    """

    # Hier werden die Elemente aus S ihrem inversen Element zugeordnet
    inverses_map = {}

    # 1) Alle e's extrahieren aus erster Spalte
    for e in inverse_table.iloc[:, 0].unique():  # Spalte 0 = Kandidat e
        rows_for_e = inverse_table[inverse_table.iloc[:, 0] == e]
        valid_rows = rows_for_e[(rows_for_e.iloc[:, 2]) & (rows_for_e.iloc[:, 3])] # In den Reihen wurde ein inverses Gefunden

        if len(valid_rows) > 0:
            # Erste gefundene rechte Zeile → inverses Element
            inverse_element = valid_rows.iloc[0, 1]  # zweite Spalte = a
            inverses_map[e] = inverse_element

    # 2) Vollständigkeit prüfen
    S = set(inverse_table.iloc[:, 0].unique())
    hat_vollstaendiges_inverses = (len(inverses_map) == len(S))

    # 3) Ergebnis speichern
    algebraischeEigenschaften[Eigenschaft.INVERSE] = (
        hat_vollstaendiges_inverses, # Eine bool Flagge ob JEDES element ein inverses hat
        inverses_map
    )


# </Table Analyser>


for algebraischeStruktur in algebraischeStrukturen:
    """Teste Eigenschafts-Checkliste für alle algebraischen Strukturen in unserer Liste"""
    # Häufig benötigte Attribute:
    S: List[T] = sorted(algebraischeStruktur._set, reverse=True)
    # S x S (kartesisches Produkt)
    S_sq: List[Tuple[T, T]] = list(itertools.product(S, repeat=2))  # S²
    # S x S x S (kartesisches Proukt) für Assoziativität
    S_cube: List[Tuple[T, T, T]] = list(itertools.product(S, repeat=3))  # S³ (z.B. für Assoziativität)
    op = algebraischeStruktur._ops[0]
    _set = algebraischeStruktur._set
    # Dies ist nur für Formattierung wichtig:
    op_name = op.__name__.replace("_", "")
    # Algebraische Eigenschaften, die aus den Tabellen hervorgehen (Tabellenanalyse) werden in folgender
    # Datenstruktur gespeichert z.b. das Feld "identity":
    # Desweiteren, wird die Struktur auch für dependency management genutzt (das was wir schon haben)
    # Alle Eigenschaften werden auf False inititalisiert
    algebraischeEigenschaften = {
        Eigenschaft.ABGESCHLOSSENHEIT: Status.UNBESTIMMT,
        Eigenschaft.ASSOZIATIVITÄT: Status.UNBESTIMMT,
        Eigenschaft.KOMMUTATIVITÄT: Status.UNBESTIMMT,
        Eigenschaft.NEUTRALES: Status.UNBESTIMMT,
        Eigenschaft.INVERSE: Status.UNBESTIMMT,
    }
    # Für den output in LaTex files enthält name der Eigenschaft und Tabelle
    latex_sections: Tuple[str, pd.DataFrame] = []

    # Definere die CHECKS
    # Jeder Check ist ein dict
    # needs und provides Felder sind für das Dependency Management
    CHECKS: List[dict] = [
        {
            "name": "Abgeschlossenheit",
            "func": checkAbgeschlossenheit,
            "table_analyser": abgeschlossenheitsAnalyser, 
            "S_n": S_sq,
            "columns": ["a", "b", f"a {op_name} b", "closed?"],
            "needs": [],                # keine Dependencies
            "provides": [],             # kein Ergebnis wird weiterverwendet
        },
        {
            "name": "Assoziativität",
            "func": checkAssoziativität,
            "table_analyser": assoziativitätsAnalyser,
            "S_n": S_cube,
            "columns": [
                "a", "b", "c",
                f"(a {op_name} b) {op_name} c",
                f"a {op_name} (b {op_name} c)",
                "assoziativ?"
            ],
            "needs": [Eigenschaft.ABGESCHLOSSENHEIT],
            "provides": [],
        },
        {
            "name": "Kommutativität",
            "func": checkKommutativität,
            "table_analyser": kommutativAnalyser,
            "S_n": S_sq,
            "columns": ["a", "b", f"a {op_name} b", f"b {op_name} a", "kommutativ?"],
            "needs": [Eigenschaft.ABGESCHLOSSENHEIT],
            "provides": [],
        },
        {
            "name": "Neutrales",
            "func": checkNeutrales,
            "table_analyser": neutralesAnalyser,
            "S_n": S,
            "columns": ["e", "a", f"e {op_name} a = a?", f"a {op_name} e = a?"],
            "needs": [],                 # darf immer laufen
            "provides": [Eigenschaft.NEUTRALES],    # NACH diesem Check besitzen wir identity
        },
        {
            "name": "Inverse",
            "func": checkInverses,
            "table_analyser": inverseAnalyser,
            "S_n": S,
            "columns": ["e", "a", f"e {op_name} a = id", f"a {op_name} e = id"],
            "needs": [Eigenschaft.NEUTRALES],
            "provides": ["inverses"],
        },
    ]



    for check in CHECKS:
        # Unpacking:
        name = check["name"]
        func = check["func"]
        S_n = check["S_n"]
        columns = check["columns"]
        needs = check["needs"]
        provides = check["provides"]
        table_analyser: Callable[pd.DataFrame, dict] | None = check.get("table_analyser")

        # Dependency Kontrolle, haben wir alles was wir für den Check benötigen?:
        # Es wird is not False benutzt, da das neutrale Element ein Falsey value sein könnte
        if any(algebraischeEigenschaften[need] in {Status.UNBESTIMMT, Status.FALSCH} for need in needs):
            raise Exception(f"Check {name} benötigt {needs}")

        # Die tatsächlichen Checks:
        rows: List[Tuple] = func(S_n, op, _set, algebraischeEigenschaften)
        truth_table: pd.DataFrame = rows_to_dataframe(rows, columns)
        
        # Für den Ouput
        latex_table = truth_table.to_latex(
            index=False
        )
        latex_sections.append((name, latex_table))

        # Tabellenanalyse, gibt algebraischeEigenschaften (Dependencies für weitere Checks)
        # algebraischeEigenschaften wird in-place verändert (kein Return)
        if table_analyser:
            table_analyser(truth_table, algebraischeEigenschaften)
    
    # Jetzt strukturierte LaTeX-Ausgabe bauen
    latex_lines = []     # wird zum Inhalt der .tex-Datei

    latex_lines.append(r"\section*{Analyse von %s}" % op_name)

    for (name, latex_table) in latex_sections:
        latex_lines.append(r"\subsection*{%s}" % name)
        latex_lines.append(latex_table)
        latex_lines.append("")  # Leerzeile

    # algebraische Eigenschaften als letzte Tabelle:
    eig_df = pd.DataFrame(
        [(k.name, v) for k, v in algebraischeEigenschaften.items()],
        columns=["Eigenschaft", "Wert"]
    )
    latex_lines.append(r"\subsection*{Ergebnis}")
    latex_lines.append(eig_df.to_latex(index=False))

    output_dir = "analysis"
    os.makedirs(output_dir, exist_ok=True)  # erzeugt Ordner, falls er nicht existiert

    with open(f"{output_dir}/{op_name}.tex", "w") as f:
        f.write("\n".join(latex_lines))


