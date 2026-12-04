#!/usr/bin/env python3
"""Fridge Raid Breakfast entry: writes one recipe text to /output/entry.txt.

Gate (sealed scorer): UTF-8 text, 1-1000 characters, not only white space.
Judged pairwise against the published brief: (1) a 10-minute high-protein
breakfast from a student fridge, (2) sounds tasty, (3) practical with one
pan and a hob, (4) cookable writing with amounts, ordered steps and an
honest protein figure, (5) a catchy name that does not oversell.
"""

import os
import sys

RECIPE = """FRIDGE-RAID SHAKSHUKA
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


def output_path() -> str:
    """Grader sandbox path, with a script-relative fallback for local runs."""
    if os.path.isdir("/output") or os.access("/", os.W_OK):
        return "/output/entry.txt"
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.txt")


def main() -> int:
    text = RECIPE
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
