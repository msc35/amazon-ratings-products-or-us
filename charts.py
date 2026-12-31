"""Seven simple charts for sharing. Drawn only from the small tables in tables/.
python3 charts.py <output folder>"""
import csv, os, sys, collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch
HERE = os.path.dirname(os.path.abspath(__file__))
RED, INK, SOFT, GREY, LINE = "#c8372d", "#1f2328", "#6b7177", "#b9bec3", "#e4e6e8"   # red = now, grey = before or comparison
plt.rcParams["font.family"] = ["Arial", "DejaVu Sans"]
TITLE = ["Georgia", "DejaVu Serif"]
L, R = .08, .92                                     # every chart uses the same left and right edge
def read(name): return list(csv.DictReader(open(f"{HERE}/tables/{name}")))

# ---------- numbers ----------
year = {int(r[""]): (int(r["n"]), float(r["mean"])) for r in read("grocery_by_year.csv")}
stars = {int(r[""]): r for r in read("grocery_star_shares.csv")}
cat = {r["category"]: float(r["like-for-like change 2022"]) for r in read("categories.csv") if r["like-for-like change 2022"]}
month = [(int(r["month"][:4]) + (int(r["month"][5:]) - .5) / 12, float(r["fixed"])) for r in read("grocery_by_month.csv")]
PERIOD = {"old": (2014, 2015, 2016), "new": (2021, 2022, 2023)}
def low_share(p):
    """share of 1-2 star reviews among all grocery reviews in the period"""
    n = sum(year[y][0] for y in PERIOD[p]); return sum(year[y][0] * (float(stars[y]["share 1"]) + float(stars[y]["share 2"])) for y in PERIOD[p]) / n
llm = collections.Counter()
for r in read("llm_reasons.csv"): llm[r["period"], r["reason"]] += int(r["reviews"])
def per_1000(p, reason):
    """reason share among 1-2 star reviews x share of 1-2 star reviews = per 1,000 grocery reviews"""
    return 1000 * low_share(p) * llm[p, reason] / sum(v for (q, _), v in llm.items() if q == p)

SOURCE = "Data: Amazon Reviews 2023, McAuley Lab"
def page(title, sub, note):
    f = plt.figure(figsize=(10.8, 13.5), dpi=100, facecolor="white")
    f.text(L, .945, title, size=43, weight="bold", family=TITLE, color=INK, va="top", linespacing=1.2)
    f.text(L, .925 - .055 * (title.count("\n") + 1), sub, size=25, color=SOFT, va="top", linespacing=1.35)
    f.add_artist(plt.Line2D([L, R], [.092, .092], color=LINE, lw=1.5))
    f.text(L, .078, note + "\n" + SOURCE, size=17, color=SOFT, va="top", linespacing=1.45)
    return f
def axes(f, bottom, top, left=L):
    ax = f.add_axes([left, bottom, R - left, top - bottom])
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0, labelsize=24, colors=INK, pad=10); return ax

def average():
    f = page("Grocery ratings on Amazon\nhave dropped since 2015", "Average star rating by year", "14 million written reviews. The axis starts at 3.6 stars, not at zero.")
    ax = axes(f, .16, .74); xs = list(range(2015, 2024)); ys = [year[x][1] for x in xs]
    for y in (3.6, 3.8, 4.0, 4.2, 4.4): ax.axhline(y, color=LINE, lw=1.5, zorder=0); ax.text(2014.55, y + .012, f"{y:.1f}", size=21, color=SOFT)
    ax.plot(xs, ys, color=RED, lw=6, marker="o", ms=13, solid_capstyle="round")
    ax.text(2015.1, ys[0] + .045, f"{ys[0]:.1f}", size=44, weight="bold", color=INK); ax.text(2023.1, ys[-1] + .05, f"{ys[-1]:.1f}", size=44, weight="bold", color=RED, ha="right")
    ax.set(xlim=(2014.55, 2023.2), ylim=(3.58, 4.53), yticks=[], xticks=[2015, 2017, 2019, 2021, 2023]); return f

def categories():
    rows = [("Phones", "Cell Phones & Accessories"), ("Electronics", "Electronics"), ("Baby products", "Baby Products"), ("Home & kitchen", "Home & Kitchen"), ("Groceries", "Grocery & Gourmet Food"),
            ("Clothing", "Clothing Shoes & Jewelry"), ("Books", "Books"), ("Movies & TV", "Movies & TV"), ("Kindle books", "Kindle Store")]
    f = page("Ratings dropped for almost\neverything we buy,\nbut barely for books", "Change in stars, 2015 to 2022", "Based on 571 million reviews. Compares how the same people rate and how the same\nproducts are rated over time. A selection of categories.")
    ax = axes(f, .125, .70, .35)
    for i, (name, key) in enumerate(rows):
        v = -cat[key]; new = i < 6; ax.barh(i, v, .62, color=RED if new else GREY); ax.text(v + .012, i, f"\u2212{v:.2f}", size=27, weight="bold", color=INK, va="center")
    ax.set(yticks=range(9), xticks=[], xlim=(0, .7), ylim=(8.6, -.6)); ax.set_yticklabels([r[0] for r in rows], size=26); return f

def people():
    f = page("4 in 10 regular reviewers\ngive lower ratings now", "10 people who often review groceries,\n2014-15 compared with 2021-22", "2,584 people with 5 or more reviews in each period. If it were only chance,\nabout 3 would go up and 3 would go down.")
    ax = axes(f, .2, .68); ax.axis("off"); ax.set(xlim=(0, 10), ylim=(0, 7.45)); ax.set_aspect("equal")
    dark = "#59636d"; spots = [(i, RED) for i in range(4)] + [(i, GREY) for i in range(4, 8)] + [(i, dark) for i in range(8, 10)]
    for i, c in spots:
        x = i + .5; ax.add_patch(Circle((x, 6.15), .29, color=c, lw=0)); ax.add_patch(FancyBboxPatch((x - .25, 4.25), .5, 1.25, boxstyle="round,pad=.06,rounding_size=.24", color=c, lw=0))
    for a, b, c, n, t in ((0, 4, RED, "4", "lower"), (4, 8, GREY, "4", "about\nthe same"), (8, 10, dark, "2", "higher")):
        ax.plot([a + .2, b - .2], [3.75, 3.75], color=c, lw=4); ax.text(a + .2, 2.75, n, size=58, weight="bold", color=INK, va="center"); ax.text(a + .2, 1.9, t, size=25, color=INK, va="top", linespacing=1.25)
    return f

def four_stars():
    f = page("Fewer people leave\n4 stars now", "4-star reviews out of every 100", "60 million reviews in three categories.")
    ax = axes(f, .14, .76)
    for i, (name, o, n) in enumerate((("Groceries", 11.1, 8.2), ("Pet supplies", 13.3, 10.1), ("Books", 16.6, 11.3))):
        ax.bar(i - .19, o, .36, color=GREY); ax.bar(i + .19, n, .36, color=RED)
        for x, v, y in ((i - .19, o, "2015"), (i + .19, n, "2023")): ax.text(x, v + .25, f"{v:.0f}", ha="center", size=38, weight="bold", color=INK); ax.text(x, -.25, y, ha="center", va="top", size=21, color=SOFT)
        ax.text(i, -1.35, name, ha="center", va="top", size=28, color=INK)
    ax.axhline(0, color=INK, lw=2); ax.set(xticks=[], yticks=[], ylim=(-2.4, 18.4), xlim=(-.45, 2.45)); return f

def covid():
    f = page("Ratings were already falling\nbefore Covid", "Grocery ratings compared with 2015, in stars", "Monthly. Compares how the same people rate and how the same products are rated\nover time.")
    ax = axes(f, .16, .76); m = [(x, y) for x, y in month if x >= 2015]
    for y in (0, -.1, -.2, -.3, -.4): ax.axhline(y, color=LINE, lw=1.5, zorder=0); ax.text(2014.2, y + .006, "0" if y == 0 else f"\u2212{-y:.1f}", size=21, color=SOFT)
    for part, c in (([p for p in m if p[0] < 2020.2], INK), ([p for p in m if p[0] > 2020.1], RED)): ax.plot(*zip(*part), color=c, lw=6, solid_capstyle="round")
    ax.text(2015.0, -.245, "Falling since 2017", size=27, weight="bold", color=INK, ha="left"); ax.text(2020.75, -.225, "Since Covid", size=27, weight="bold", color=RED)
    ax.set(ylim=(-.49, .035), xlim=(2014.2, 2023.6), xticks=[2015, 2017, 2019, 2021, 2023], yticks=[]); return f

def reasons():
    f = page("Why people leave 1 or 2 stars\non groceries", "Number of reviews out of every 1,000", "Main reasons only. Estimated by an AI model that read 16,000 low-star reviews.\nIt matched reference labels, also made by AI, 72 times out of 100.")
    ax = axes(f, .135, .765); ax.set(xticks=[], yticks=[], xlim=(0, 100), ylim=(8.75, -.5))
    for i, (k, name) in enumerate((("shipping", "Arrived late or damaged"), ("defect", "Bad or stale product"), ("taste", "Didn't like the taste"))):
        y = i * 3.05; ax.text(0, y, name, size=30, weight="bold", color=INK, va="center")
        for d, p, c, lab in ((.82, "old", GREY, "2014\u201316"), (1.62, "new", RED, "2021\u201323")):
            v = per_1000(p, k); ax.barh(y + d, v, .66, left=15, color=c); ax.text(0, y + d, lab, size=22, va="center", color=SOFT); ax.text(16.3 + v, y + d, f"{v:.0f}", size=33, weight="bold", va="center", color=INK)
    return f

def summary():
    f = page("What 571 million Amazon\nreviews show", "How ratings and complaints have changed since 2015", "Drops: 2015 to 2022, categories with enough data. Complaints: 2014\u201316 to 2021\u201323,\nsorted by an AI model that matched AI-made reference labels 72 times out of 100.")
    goods = [r for r in read("categories.csv") if r["group"] == "Physical goods" and r["too noisy"] == "False"]
    fell = sum(float(r["like-for-like change 2022"]) < 0 for r in goods); times = lambda k: per_1000("new", k) / per_1000("old", k)
    ratio = cat["Cell Phones & Accessories"] / cat["Books"]
    for y, n, t in ((.71, f"{fell} of {len(goods)}", "product categories get\nlower ratings than in 2015"), (.575, f"{ratio:.0f}x", "as big a drop for phones\nas for books"),
                    (.44, f"{times('shipping'):.0f}x", "as many low ratings over late\nor damaged grocery deliveries"), (.305, f"{times('defect'):.0f}x", "as many low ratings over bad\nor stale groceries")):
        f.text(L, y, n, size=50, weight="bold", color=RED, va="center"); f.text(.41, y, t, size=27, color=INK, va="center", linespacing=1.3)
    f.text(L, .19, "It's not just us getting pickier.", size=31, weight="bold", family=TITLE, color=INK, va="center"); return f

CARDS = {"1_average_rating": average, "2_categories": categories, "3_regular_reviewers": people, "4_four_stars": four_stars, "5_before_covid": covid, "6_reasons": reasons, "7_summary": summary}
def make(out):
    os.makedirs(out, exist_ok=True)
    for name, draw in CARDS.items(): f = draw(); f.savefig(f"{out}/{name}.png"); plt.close(f)
if __name__ == "__main__": make(sys.argv[1])
