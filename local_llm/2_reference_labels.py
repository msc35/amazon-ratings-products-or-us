"""Reference labels written by Claude BEFORE any model output was seen. Not human labels."""
import json, collections
L = {
 "changed": [5,23,29,33,38,80,92],
 "defect": [8,17,20,28,30,40,45,50,56,59,61,81,83,85,87,95,96,100],
 "taste": [1,2,7,9,10,11,12,13,15,16,18,24,26,27,31,32,34,35,37,43,51,53,55,57,58,63,68,69,71,73,74,78,84,88,90,91,93,98,99],
 "price": [36,46,49,77,89],
 "shipping": [19,22,25,39,41,62,64,65,66,72,97],
 "wrong": [4,42,44,52,67,70,75,79,82],
 "other": [3,6,14,21,47,48,54,60,76,86,94]}
AMBIGUOUS = [1,2,4,18,20,23,38,41,45,49,61,67,72,82,85,86,92,93,96]   # two labels are defensible
ref = {i: k for k, v in L.items() for i in v}
assert sorted(ref) == list(range(1, 101)) and sum(map(len, L.values())) == 100
json.dump({"labels": ref, "ambiguous": AMBIGUOUS}, open("results/reference_labels.json", "w"), indent=0)
print(collections.Counter(ref.values()))
