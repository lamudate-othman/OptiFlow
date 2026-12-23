# FlowShop • Ordonnancement sur deux machines

Application Python et Tkinter pour comparer les plannings de 2 à 9 tâches sur deux machines en série. Les diagrammes de Gantt utilisent la même échelle. Les horaires sont exportables en CSV.

## Lancement

Avec Python 3.9 ou plus récent et Tkinter, exécuter dans le dossier du projet

```bash
python main.py
```

Sous Windows, on peut utiliser `py main.py`. Sous Linux, installer `python3-tk` si nécessaire puis utiliser `python3 main.py`.

## Reproduire les résultats du rapport

- **Calculer et comparer** applique la règle de Johnson aux quatre tâches initiales. Le Cmax passe de 24 à 23.
- **Exemple du rapport** charge les matrices de préparation et recherche la meilleure permutation. Le Cmax passe de 35 à 30. Le premier réglage est nul et les préparations sont non anticipées.
- **Comparer le TD2** ouvre une comparaison sur les neuf tâches du sujet. Pour LPT, J4 précède J3 en cas d’égalité, comme dans le corrigé.

| Règle | Cmax | TFT | TT |
|---|---:|---:|---:|
| Johnson | 58 | 293 | 142 |
| LPT | 64 | 389 | 217 |
| EDD | 61 | 336 | 164 |

## Code et tests

- [main.py](main.py) lance l’application.
- [ui.py](ui.py) gère la saisie, les diagrammes et l’export.
- [optimizer.py](optimizer.py) calcule les séquences et les indicateurs.
- [test_flow.py](test_flow.py) vérifie les résultats avec `python -m unittest -v`.
