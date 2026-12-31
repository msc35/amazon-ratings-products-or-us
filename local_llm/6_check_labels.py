"""Reference labels for the second 100 reviews, by Claude, BEFORE any model output on them. Not human labels."""
import json, collections
L = {
 "changed": [14,61,63,66,84,86],
 "defect": [22,25,29,33,35,36,42,45,51,56,58,59,62,65,67,77,80,88,93,99],
 "taste": [1,3,6,7,10,12,15,16,20,21,23,27,28,30,32,34,40,41,43,44,46,48,49,50,53,54,64,68,69,71,73,74,81,82,85,87,90,92,94,98,100],
 "price": [4,5,19,37,38,52,75],
 "shipping": [2,9,18,24,31,55,57,70,72,89],
 "wrong": [8,11,13,47,60,95,96,97],
 "other": [17,26,39,76,78,79,83,91]}
AMBIGUOUS = [2,5,8,14,15,28,36,46,47,51,56,62,63,64,75,76,79,80,82,88,89,93,96]
ref = {i: k for k, v in L.items() for i in v}
assert sorted(ref) == list(range(1, 101)) and sum(map(len, L.values())) == 100
json.dump({"labels": ref, "ambiguous": AMBIGUOUS}, open("results/reference_labels2.json", "w"), indent=0)
print({k: len(v) for k, v in L.items()})
