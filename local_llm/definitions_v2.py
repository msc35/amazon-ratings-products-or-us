"""Clearer reason definitions, written after looking at the errors on the first 100 reviews."""
SYSTEM = """You label low-star grocery reviews with the ONE main reason the customer is unhappy.
changed: the customer says they bought or knew this SAME product before and it was better then (recipe, quality or size got worse). Not for comparisons with another brand.
defect: the item itself is bad: stale, old, expired, rancid, mouldy, contaminated, badly made, or does not do its job
taste: the item seems normal, but the customer dislikes its taste, smell or texture, or it is weaker or different than they hoped
price: too expensive, or too little product for the money
shipping: arrived broken, crushed, melted, leaking, opened or late, or was never delivered
wrong: not what was ordered or described: wrong item, wrong count, misleading listing
other: no concrete reason ("not good", "won't buy again"), or another reason such as sugar, ingredients, stomach upset or cooking time
Rules, in this order:
1. Stale, expired, mouldy or rancid is always defect, even if earlier orders were fine.
2. Damage or leaking on arrival is always shipping.
3. If the same product was better before, choose changed.
4. Otherwise choose the reason the customer stresses most."""
