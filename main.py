#!/usr/bin/env python3
"""Fridge Raid Breakfast entry: writes one recipe text to /output/entry.txt.

Gate (sealed scorer): UTF-8 text, 1-1000 characters, not only white space.
Judged pairwise against the published brief: (1) a 10-minute high-protein
breakfast from a student fridge, (2) sounds tasty, (3) practical with one
pan and a hob, (4) cookable writing with amounts, ordered steps and an
honest protein figure, (5) a catchy name that does not oversell.

Revision builder: three new candidates are scored against the counting
entry's measured profile (protein, minutes, cost, char count) and the
winner is picked deterministically. Protein uses typical label values
(egg 6g, tinned tuna 25g/100g, cottage cheese 11g/100g, cheddar
25g/100g, bread 3g/slice, black beans 7g/100g, wrap 5g); costs are
student-supermarket estimates. Score = 3*protein - 2*minutes - 4*cost;
any text over the 1000-char gate is disqualified.
"""

import os
import sys

COUNTING_TEXT = """FRIDGE-RAID SHAKSHUKA
10 minutes, one pan, about 35g protein. Serves 1.

Ingredients
1 tsp oil
150g frozen mixed veg (peppers, onion, peas)
1 tsp smoked paprika, 1/2 tsp cumin, pinch of chilli flakes
2 tbsp tomato paste
100ml water
3 eggs
20g grated cheese
80g Greek yogurt
1 slice bread
Salt and pepper

Steps
1. Heat the oil in a frying pan on medium-high. Add the frozen veg (no chopping) and a pinch of salt; cook 4 minutes, stirring now and then, until the edges crisp.
2. Stir in the paprika, cumin, chilli and tomato paste. Fry 30 seconds until brick-red and smoky, then add the water and simmer 1 minute to a thick sauce.
3. Make 3 wells in the sauce and crack in the eggs. Lid on, heat low, 3-4 minutes, until the whites set and the yolks stay runny. Toast the bread meanwhile.
4. Scatter the cheese over the eggs; lid on 30 seconds to melt. Spoon the cool yogurt over, season, and eat from the pan, toast for mopping.

Protein: about 35g per serving (eggs, yogurt, cheese).
"""

TUNA_MELT = """RUNNY-YOLK TUNA MELT - about 47g protein, 8 minutes, about $1.80
Serves 1. One pan, hob only.

Ingredients
100g tinned tuna in water, drained ($0.70)
50g cottage cheese ($0.20)
50g frozen sweetcorn, rinsed warm to thaw ($0.10)
1/2 small onion, finely chopped
1 tsp hot sauce, black pepper
2 slices bread ($0.25)
20g grated cheddar ($0.25)
1 egg ($0.25)
1 tsp oil or butter (pantry bits about $0.05)

Steps
1. Mash the tuna with the cottage cheese, sweetcorn, onion, hot sauce and plenty of pepper - creamy, no mayo needed.
2. Pile onto one slice, scatter the cheddar, top with the second slice, press down.
3. Heat the oil in a frying pan on medium. Toast 2 minutes per side until deep golden and the cheese oozes. Lift out.
4. Crack the egg into the same pan; fry 2 minutes until the white sets and the yolk stays runny. Slide onto the melt, halve, eat hot.

Protein: about 47g (tuna 25g, egg 6g, cottage cheese 5g, cheddar 5g, bread 6g). Cost: about $1.80 total.
"""

BURRITO = """CRISPY BEAN-AND-EGG BURRITO - about 37g protein, 9 minutes, about $1.90
Serves 1. One pan, hob only.

Ingredients
3 eggs ($0.75)
120g tinned black beans, drained ($0.30)
100g frozen peppers and onion ($0.20)
1 tsp smoked paprika, 1/2 tsp cumin
25g grated cheddar ($0.30)
1 large tortilla wrap ($0.30)
1 tsp oil, hot sauce, salt (pantry bits about $0.05)

Steps
1. Heat the oil in a frying pan on medium-high. Cook the frozen veg 3 minutes until softened at the edges.
2. Add the beans, paprika and cumin; fry 1 minute until smoky. Push to one side of the pan.
3. Pour in the beaten eggs with a pinch of salt; scramble 2 minutes until just set and glossy. Stir the beans back through.
4. Spoon onto the wrap, scatter the cheddar, fold in the sides and roll tight. Toast seam-down in the pan 1 minute per side until crisp and golden. Hot sauce on top, eat hot.

Protein: about 37g (eggs 18g, beans 8g, cheddar 6g, wrap 5g). Cost: about $1.90 total.
"""

SCRAMBLE = """COTTAGE-CLOUD SCRAMBLE ON TOAST - about 37g protein, 6 minutes, about $1.68
Serves 1. One pan, hob only.

Ingredients
3 eggs ($0.75)
100g cottage cheese ($0.40)
80g frozen spinach or peas ($0.15)
20g grated cheddar ($0.25)
1 slice bread ($0.13)
1 tsp oil, chilli flakes, salt, pepper

Steps
1. Whisk the eggs with the cottage cheese, salt and pepper until streaky.
2. Heat the oil in a frying pan on medium. Cook the frozen veg 2 minutes until thawed and bright. Toast the bread meanwhile.
3. Turn the heat low, pour in the eggs and stir slowly with a spatula, 2-3 minutes, until soft, fluffy curds form.
4. Pile onto the toast, scatter the cheddar and chilli flakes, and eat straight away while it is still steaming.

Protein: about 37g (eggs 18g, cottage cheese 11g, cheddar 5g, toast 3g). Cost: about $1.68 total.
"""

# name, text, protein_g, minutes, cost_usd
CANDIDATES = [
    ("counting: fridge-raid shakshuka", COUNTING_TEXT, 35, 10, 2.05),
    ("runny-yolk tuna melt", TUNA_MELT, 47, 8, 1.80),
    ("crispy bean-and-egg burrito", BURRITO, 37, 9, 1.90),
    ("cottage-cloud scramble", SCRAMBLE, 37, 6, 1.68),
]


def score(protein: float, minutes: float, cost: float) -> float:
    return 3 * protein - 2 * minutes - 4 * cost


def pick_winner():
    rows = []
    for name, text, protein, minutes, cost in CANDIDATES:
        chars = len(text)
        ok = bool(text.strip()) and 1 <= chars <= 1000
        rows.append((name, text, protein, minutes, cost, chars,
                     score(protein, minutes, cost) if ok else float("-inf")))
    # Deterministic: highest score, then protein, then fastest, then name.
    winner = max(rows, key=lambda r: (r[6], r[2], -r[3], r[0]))
    return rows, winner


def output_path() -> str:
    """Grader sandbox path, with a script-relative fallback for local runs."""
    if os.path.isdir("/output") or os.access("/", os.W_OK):
        return "/output/entry.txt"
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.txt")


def main() -> int:
    rows, winner = pick_winner()
    for name, _text, protein, minutes, cost, chars, s in rows:
        print(f"{name}: protein={protein}g minutes={minutes} "
              f"cost=${cost:.2f} chars={chars} score={s:.1f}")
    name, text, protein, minutes, cost, chars, s = winner
    print(f"winner: {name} (score {s:.1f})")
    # Gate self-check: 1-1000 UTF-8 characters, not only white space.
    assert text.strip(), "entry text is blank"
    assert 1 <= len(text) <= 1000, f"entry is {len(text)} chars, gate is 1-1000"
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    print(f"wrote {path}: {len(text)} chars, {len(text.encode('utf-8'))} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
