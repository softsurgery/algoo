# Algoo

Modern Integrated Development Environment (IDE) developed by **[softsurgery](https://github.com/softsurgery)** with **PyQt 5**, inspired by the educational ergonomics of **Thonny**, specifically designed to compile and execute educational algorithms.

🔗 **GitHub Repository:** [https://github.com/softsurgery/algoo](https://github.com/softsurgery/algoo)

---

## Key Features

### 1. Modern and Ergonomic Interface (Inspired by Thonny)
- **Ergonomic toolbar:** Large, modern icon buttons for `New`, `Open`, `Save`, `Run` (Green F5), `Translate to Python` (Blue/Gold F6), `Stop` (Red Esc), `Exemples Bac` dropdown menu, and `Light / Dark Theme` toggle.
- **Quick algorithmic symbol insertion bar:** One-click insertion of common algorithmic symbols (`←`, `≠`, `≤`, `≥`, `∈`, `[vi .. vf]`, `{..}`, `Div`, `Mod`) as well as conditional and iterative structure blocks (`Si`, `Pour`, `Tant que`, `Répéter`, `Selon`) while automatically preserving the current indentation across the entire block.
- **Multi-tab algorithm editor:**
  - Line numbering with active line highlighting.
  - Full syntax highlighting for algorithms (keywords, simple and structured types, built-in functions, operators, strings, and comments).
  - Smart automatic indentation after `DEBUT`, `Alors`, `Sinon`, `Faire`, `Selon`, `Répéter`.
  - Visual error reporting at the exact line.
- **Interactive Console / Shell (Bottom panel):**
  - Non-blocking asynchronous execution via `QProcess` (the interface never freezes).
  - Native interactive handling of the `Lire(x)` input operation via the `>>>` command prompt.
  - Color-coded output (standard output, prompts in blue, input in purple, errors in red).
  - Instant forced stop in case of an infinite loop.

### 2. Multifunctional Side Panel
- **Generated Python Code:** Real-time display of Python 3 code translated according to implementation rules (using `numpy.array`, dictionaries for records, `match/case` for `Selon`, modular imports, automatic conversions). Option to copy the code or export it as a `.py` file.
- **Variable Inspector:** Tabular display of active variables, their algorithmic types, and their values.
- **T.D.O. & T.D.N.T. Table:** Visualization and automatic analysis of the Object Declaration Table (Objects, Types/Natures, and Python equivalents) and New Types.
- **Snippets & Collections:** Library of algorithmic code organized by collections with Markdown explanatory sheets and direct insertion into the editor.
- **Assistant & Guide:** Summary sheets and cheat sheets with high-visibility syntax highlighting (light and dark modes) and automatic educational tips on syntax or runtime errors.

---

## Algorithm and Python Equivalents

| Algorithmic Syntax | Python Implementation |
|-----------------------------|---------------------------------|
| `Lire(x)` | `x = input()` / conversion according to TDO type |
| `Écrire(...)` | `print(..., end='')` |
| `Écrire_nl(...)` | `print(...)` |
| `x ← expr` or `x <- expr` | `x = expr` |
| `Tableau de N Entier` | `array([0] * N)` (`from numpy import array`) |
| `Tableau de N lignes * M colonnes` | `array([[0] * M] * N)` |
| `Enregistrement` | `dict(champ1=..., champ2=...)` and `E['champ']` access |
| `Selon <Sélecteur>` | `match Sélecteur : case ...` (Python 3.10+) |
| `Pour i de début à fin [Pas=p]` | `for i in range(début, fin + 1, pas):` |
| `Tant que <cond> Faire` | `while <cond>:` |
| `Répéter ... Jusqu'à <cond>` | `while True: ... if <cond>: break` |
| `Fonction Nom(...) : Type` | `def Nom(...): ... return résultat` |
| `Procédure Nom(@p1, ...)` | `def Nom(p1, ...):` (pass-by-reference handling) |
| `Div`, `Mod`, `Et`, `Ou`, `Non` | `//`, `%`, `and`, `or`, `not` |
| `≠`, `≤`, `≥`, `∈ [a .. b]` | `!=`, `<=`, `>=`, `a <= x <= b` |
| `Arrondi`, `RacineCarré`, `Aléa` | `round()`, `sqrt()`, `randint()` |
| `Long`, `Pos`, `Sous_chaine` | `len()`, `ch.find()`, `ch[d:f]` |
| `Effacer`, `Majus`, `Valeur` | `ch[:d] + ch[f:]`, `ch.upper()`, `int(ch)/float(ch)` |

---

## Running the Application

Make sure PyQt5 and NumPy are installed:

```bash
python3 main.py
```

### Run compiler unit tests:

```bash
python3 -m unittest discover tests
```

---

## Included Examples & Snippets

The following examples are built into the **Exemples Bac** menu:
1. `somme_diviseurs.algo`: Finding a perfect number (`Pour` loop, `Div`, `Mod`).
2. `tri_bulles.algo`: Bubble sort with 1D NumPy arrays and random numbers (`Aléa`).
3. `palindrome.algo`: Subprogram (`Fonction`), string manipulation (`Long`, `Majus`), and `Tant que` loop.
4. `matrice_alea.algo`: 2D NumPy arrays (`lignes * colonnes`) and nested traversal.
5. `gestion_eleves.algo`: Record (`dict`) and multi-branch selection structure (`Selon`).

### Snippet Collections (`snippets/`)
- **01_Arithmetique**: `nombre_premier`, `somme_diviseurs`, `factoriel`, `puissance`, `conversions_bases` (binary, octal, hexadecimal ↔ decimal, dedicated and generic functions).
- **02_Chaines_et_Conditions**: `chaine_alphabetique`, `palindrome`, `ord_chr` (ASCII codes `Ord`/`Chr`), `chiffrement_cesar` (Caesar cipher encryption and decryption).
- **03_Tris_et_Tableaux**: `tri_bulles`, `tri_insertion`, `tri_selection`, `tri_shell`, `recherche_dichotomique`.
- **04_Matrices**: `inverser_matrice`, `matrice_alea`.
- **05_Structures_et_Enregistrements**: `gestion_eleves`, `players_ranking`.
- **06_Recursive**: `rec_factoriel`, `rec_puissance`, `rec_affichage_tableau` (2 methods: with counter `i` and by truncating `n`).

---

## Author & Contribution

- **Developer:** [softsurgery](https://github.com/softsurgery)
- **Project Repository:** [https://github.com/softsurgery/algoo](https://github.com/softsurgery/algoo)
