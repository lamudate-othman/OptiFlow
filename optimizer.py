"""Flow shop de permutation à deux machines, avec préparation non anticipée."""
from itertools import permutations

EXAMPLE = [(4, 7), (6, 3), (2, 5), (8, 4)]
SETUPS = [[[0,4,2,4], [2,0,1,4], [1,3,0,2], [2,1,3,0]],
          [[0,3,1,4], [4,0,2,1], [2,3,0,4], [1,1,2,0]]]


def johnson(jobs):
    first = sorted((j for j in jobs if j[1] < j[2]), key=lambda j: j[1])
    last = sorted((j for j in jobs if j[1] >= j[2]), key=lambda j: -j[2])
    return first + last


def schedule(jobs, matrices=None):
    """Pour chaque machine, mémoriser début du réglage, début et fin d'usinage."""
    end1 = end2 = 0
    previous = None
    operations = []
    for name, p1, p2 in jobs:
        s1 = s2 = 0
        if matrices is not None and previous is not None:
            s1, s2 = (m[previous, name] for m in matrices)
        step1 = (end1, end1+s1, end1+s1+p1)
        end1 = step1[2]
        ready = max(end1, end2)
        step2 = (ready, ready+s2, ready+s2+p2)
        end2 = step2[2]
        operations.append((name, step1, step2))
        previous = name
    return operations, end2


def optimize(jobs, matrices=None):
    if not 2 <= len(jobs) <= 9:
        raise ValueError("Choisir entre 2 et 9 tâches.")
    if matrices is None:
        return johnson(jobs), "Johnson"
    best = min(permutations(jobs), key=lambda seq: schedule(seq, matrices)[1])
    return list(best), "Recherche exhaustive"

TD2 = list(zip([f'J{i}' for i in range(1,10)], [2,5,9,6,8,9,3,8,5], [3,7,4,7,6,7,6,9,3]))
DUE = dict(zip([j[0] for j in TD2], [13,25,15,28,30,17,14,10,20]))


def compare_td2():
    orders = {
        'Johnson': optimize(TD2)[0],
        'LPT': sorted(TD2, key=lambda j: (j[1]+j[2], j[0]), reverse=True),
        'EDD': sorted(TD2, key=lambda j: DUE[j[0]])
    }
    rows = []
    for rule,order in orders.items():
        ops,end = schedule(order)
        tft = sum(step[2] for _,_,step in ops)
        tt = sum(max(0,step[2]-DUE[name]) for name,_,step in ops)
        rows.append((rule,ops,end,tft,tt))
    return rows
