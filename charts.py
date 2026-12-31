"""Seven simple cards, each one idea. Drawn only from the small tables in tables/.
python3 charts.py en|tr <output folder>"""
import csv, os, sys, collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch
HERE = os.path.dirname(os.path.abspath(__file__))
BLUE, ORANGE, INK, SOFT, GREY = "#257de0", "#f47230", "#191919", "#666666", "#d5d5d5"
plt.rcParams["font.family"] = ["Arial", "DejaVu Sans"]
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

T = {"en": {
 "src": "Amazon Reviews 2023 (McAuley Lab)",
 1: ("We give fewer stars\nthan we used to", "Average star rating of groceries on Amazon", "14 million grocery reviews. Written reviews only. Scale zoomed in."),
 2: ("We cooled on things.\nNot so much on stories.", "Stars lost from 2015 to 2022,\nsame person and same product compared", "571 million star ratings analysed. Other goods fell too.\nStatistical comparison.",
     ["Phones", "Electronics", "Baby products", "Home & kitchen", "Groceries", "Clothing", "Books", "Movies & TV", "Kindle books"], "Things", "Stories"),
 3: ("Which one are you?", "Out of 10 people who often review groceries,\n2014-15 compared with 2021-22", "2,584 frequent reviewers. By luck alone it would be about 3 and 3.",
     ("became harder to please", "stayed about the same", "became easier to please")),
 4: ("“Good, but not perfect”\nis fading", "4-star reviews out of every 100", "60 million reviews. Books show it too.", ("Groceries", "Pet supplies", "Books")),
 5: ("The pandemic sped it up.\nIt did not start it.", "Grocery stars compared with 2015,\nsame person and same product compared", "Grocery reviews, monthly.", "Slide starts\nin 2017", "Spring 2020:\nsharp drop", "2015 level"),
 6: ("What are we unhappy about?", "Out of 1,000 grocery reviews, how many\ngave 1-2 stars mainly for this reason", "An AI model on a laptop sorted 16,000 low-star reviews.\nIt agreed with a check by another AI 72 times out of 100. Estimates.",
     (("shipping", "Late or damaged delivery"), ("defect", "Bad or stale product"), ("taste", "Didn't like the taste"))),
 7: ("So: is it the products,\nor is it us?", (("It may be the products", ("Things fell, books barely did", "More complaints about bad or stale items")), ("It may be us", ("4 stars fades even for books", "Those who rarely review fell most"))),
     "The data cannot settle it.\nWhat do you think?", "Sellers, prices, delivery and who writes reviews changed too.")},
 "tr": {
 "src": "Amazon Reviews 2023 (McAuley Lab)",
 1: ("Artık daha az\nyıldız veriyoruz", "Amazon'da gıda ürünlerinin ortalama puanı", "14 milyon gıda yorumu. Yalnızca yazılı yorumlar. Ölçek yakınlaştırılmış."),
 2: ("Eşyalardan soğuduk.\nHikâyelerden pek değil.", "2015'ten 2022'ye kaybedilen yıldız,\naynı kişi ve aynı ürün karşılaştırıldı", "571 milyon yorumun yıldızı incelendi. Diğer eşyalar da düştü.\nİstatistiksel karşılaştırma.",
     ["Telefon", "Elektronik", "Bebek ürünleri", "Ev ve mutfak", "Gıda", "Giyim", "Kitap", "Film ve dizi", "Kindle kitap"], "Eşyalar", "Hikâyeler"),
 3: ("Sen hangisisin?", "Sık gıda yorumu yazan 10 kişiden,\n2014-15'e göre 2021-22'de", "2.584 sık yorum yazan kişi. Yalnızca şans olsa yaklaşık 3'e 3 çıkardı.",
     ("daha zor beğenir oldu", "pek değişmedi", "daha kolay beğenir oldu")),
 4: ("“İyi ama mükemmel değil”\ndiyenler azalıyor", "Her 100 yorumdan kaçı 4 yıldız?", "60 milyon yorum. Kitaplarda da görülüyor.", ("Gıda", "Evcil hayvan", "Kitap")),
 5: ("Pandemi düşüşü hızlandırdı.\nAma başlatmadı.", "Gıda puanının 2015'e göre farkı (yıldız),\naynı kişi ve aynı ürün karşılaştırıldı", "Gıda yorumları, aylık.", "Düşüş 2017'de\nbaşlıyor", "2020 baharı:\nsert düşüş", "2015 seviyesi"),
 6: ("Neden mutsuzuz?", "Her 1.000 gıda yorumundan kaçı\nen çok bu yüzden 1-2 yıldız vermiş", "Mac'teki bir yapay zeka 16.000 düşük puanlı yorumu sınıflandırdı.\nBaşka bir yapay zekanın kontrolüyle 100'de 72 uyuştu. Tahmindir.",
     (("shipping", "Geç ya da hasarlı kargo"), ("defect", "Bozuk ya da bayat ürün"), ("taste", "Tadını beğenmedi"))),
 7: ("Peki sebep ürünler mi,\nbiz miyiz?", (("Ürünler olabilir", ("Eşyalar düştü, kitap neredeyse düşmedi", "Bozuk ve bayat ürün şikâyeti arttı")), ("Biz olabiliriz", ("4 yıldız kitaplarda bile azalıyor", "En çok, az yorum yazanlar düştü"))),
     "Bu veri kesin cevap vermiyor.\nSen ne düşünüyorsun?", "Satıcılar, fiyatlar, kargo ve yorum yazanlar da değişti.")}}

def card(t, sub, note, src):
    f = plt.figure(figsize=(10.8, 13.5), dpi=100, facecolor="white"); n = t.count("\n")
    f.text(.07, .95, t, size=50, weight="bold", color=INK, va="top", linespacing=1.12)
    if sub: f.text(.07, .885 - .062 * n - .012, sub, size=27, color=SOFT, va="top", linespacing=1.25)
    f.text(.07, .035, note + "\n" + src, size=17, color=SOFT, va="bottom", linespacing=1.4)
    return f
def bare(ax):
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0, labelsize=25, colors=INK)
def make(lang, out):
    os.makedirs(out, exist_ok=True); t = T[lang]; src = t["src"]
    num = lambda x, d=1: f"{x:.{d}f}".replace(".", "," if lang == "tr" else ".")
    save = lambda f, name: (f.savefig(f"{out}/{name}.png"), plt.close(f))
    # 1 the drop
    f = card(*t[1], src); ax = f.add_axes([.1, .17, .8, .52]); bare(ax)
    xs = range(2015, 2024); ys = [year[x][1] for x in xs]
    ax.plot(xs, ys, color=ORANGE, lw=9, solid_capstyle="round"); ax.scatter([2015, 2023], [ys[0], ys[-1]], s=420, color=ORANGE, zorder=3)
    ax.text(2015, ys[0] + .045, num(ys[0]) + " ★", size=54, weight="bold", ha="left"); ax.text(2023, ys[-1] - .045, num(ys[-1]) + " ★", size=54, weight="bold", ha="right", va="top")
    ax.set(xlim=(2014.7, 2023.3), ylim=(3.68, 4.55), yticks=[], xticks=[2015, 2019, 2023]); save(f, "1_fewer_stars")
    # 2 things and stories
    a = t[2]; f = card(*a[:3], src); keys = ["Cell Phones & Accessories", "Electronics", "Baby Products", "Home & Kitchen", "Grocery & Gourmet Food", "Clothing Shoes & Jewelry", "Books", "Movies & TV", "Kindle Store"]
    ax = f.add_axes([.36, .13, .56, .545]); bare(ax); pos = [0, 1, 2, 3, 4, 5, 6.9, 7.9, 8.9]
    for p, k, l in zip(pos, keys, a[3]):
        v = -cat[k]; ax.barh(p, v, .66, color=ORANGE if p < 6 else BLUE); ax.text(v + .012, p, "-" + num(v, 2), va="center", size=29, weight="bold", color=INK)
    ax.set(yticks=pos, xticks=[], xlim=(0, .72), ylim=(9.5, -.6)); ax.set_yticklabels(a[3], size=27)
    ax.text(.72, 5, a[4], size=34, weight="bold", ha="right", va="center"); ax.text(.72, 7.9, a[5], size=34, weight="bold", ha="right", va="center")
    save(f, "2_things_vs_stories")
    # 3 ten people
    a = t[3]; f = card(*a[:3], src); ax = f.add_axes([.05, .12, .9, .58]); ax.axis("off"); ax.set(xlim=(0, 9.72), ylim=(0, 7.83)); ax.set_aspect("equal")
    for y, n, c, l in ((5.75, 4, ORANGE, a[3][0]), (3.15, 4, GREY, a[3][1]), (.55, 2, BLUE, a[3][2])):
        for i in range(n):
            x = .75 + i * 1.0; ax.add_patch(Circle((x, y + 1.2), .27, color=c)); ax.add_patch(FancyBboxPatch((x - .27, y), .54, .68, boxstyle="round,pad=.04,rounding_size=.25", color=c))
        ax.text(4.75, y + 1.0, str(n), size=70, weight="bold", va="center"); ax.text(5.65, y + 1.0, l.replace(" ", "\n", 1) if len(l) > 12 else l, size=29, va="center", linespacing=1.15)
    save(f, "3_which_one_are_you")
    # 4 four stars
    a = t[4]; f = card(*a[:3], src); ax = f.add_axes([.07, .16, .86, .53]); bare(ax)
    for i, (o, n) in enumerate(((11.1, 8.2), (13.3, 10.1), (16.6, 11.3))):
        ax.bar(i - .2, o, .37, color=GREY); ax.bar(i + .2, n, .37, color=ORANGE)
        ax.text(i - .2, o + .3, f"{o:.0f}", ha="center", size=40, weight="bold", color=SOFT); ax.text(i + .2, n + .3, f"{n:.0f}", ha="center", size=40, weight="bold")
        ax.text(i - .2, .5, "2015", ha="center", size=22, color=INK); ax.text(i + .2, .5, "2023", ha="center", size=22, color=INK)
    ax.set(xticks=range(3), yticks=[], ylim=(0, 19)); ax.set_xticklabels(a[3], size=30); save(f, "4_four_stars_fading")
    # 5 pandemic
    a = t[5]; f = card(*a[:3], src); ax = f.add_axes([.12, .15, .82, .53]); bare(ax); m = [(x, y) for x, y in month if x >= 2015]
    ax.axhline(0, color=GREY, lw=3); ax.text(2023.5, .012, a[5], size=22, color=SOFT, ha="right"); ax.axvspan(2020.17, 2020.42, color="#fde3d5", lw=0)
    ax.plot(*zip(*m), color=ORANGE, lw=7, solid_capstyle="round")
    ax.annotate(a[3], (2017.4, -.075), (2015.2, -.24), size=27, weight="bold", arrowprops=dict(arrowstyle="-", color=INK, lw=2.5), va="center")
    ax.annotate(a[4], (2020.3, -.27), (2017.0, -.41), size=27, weight="bold", arrowprops=dict(arrowstyle="-", color=INK, lw=2.5), va="center")
    ax.set(ylim=(-.5, .06), xlim=(2015, 2023.55), xticks=[2015, 2017, 2019, 2021, 2023], yticks=[0, -.2, -.4]); ax.set_yticklabels(["0", num(-.2), num(-.4)]); save(f, "5_pandemic")
    # 6 reasons
    a = t[6]; f = card(*a[:3], src); ax = f.add_axes([.07, .15, .86, .61]); bare(ax); ax.set(xticks=[], yticks=[], xlim=(0, 100), ylim=(9.1, -.7))
    for i, (k, l) in enumerate(a[3]):
        o, n = per_1000("old", k), per_1000("new", k); y = i * 3.1; ax.text(0, y - .25, l, size=33, weight="bold", va="center")
        for d, v, c, lab in ((.65, o, GREY, "2014-16"), (1.5, n, ORANGE, "2021-23")):
            ax.barh(y + d, v, .72, left=15, color=c); ax.text(0, y + d, lab, size=23, va="center", color=SOFT); ax.text(16.3 + v, y + d, f"{v:.0f}", size=36, weight="bold", va="center")
    save(f, "6_reasons")
    # 7 question
    a = t[7]; f = card(a[0], "", a[3], src)
    for x, c, (h, b) in ((.735, ORANGE, a[1][0]), (.465, BLUE, a[1][1])):
        ax = f.add_axes([.07, x - .2, .86, .235]); ax.axis("off"); ax.set(xlim=(0, 1), ylim=(0, 1)); ax.add_patch(plt.Rectangle((0, 0), .018, 1, color=c))
        ax.text(.06, .82, h, size=36, weight="bold", va="center"); [ax.text(.06, .5 - .3 * i, "•  " + s, size=28, va="center") for i, s in enumerate(b)]
    f.text(.07, .215, a[2], size=38, weight="bold", va="top", linespacing=1.2); save(f, "7_products_or_us")
if __name__ == "__main__":
    make(sys.argv[1], sys.argv[2])
    for r in ("shipping", "defect", "taste", "price", "wrong", "changed", "other"): print(r, round(per_1000("old", r), 1), round(per_1000("new", r), 1))
    print("low share", low_share("old"), low_share("new"))
