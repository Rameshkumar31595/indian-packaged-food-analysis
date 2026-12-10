import pandas as pd
import matplotlib.pyplot as plt


df = pd.read_csv("india_final.csv", low_memory=False)
#print(df.shape)
#print(df.notna().sum())
#print(df["pnns_groups_1"].value_counts())

known = df[df["pnns_groups_1"] != "unknown"]
result = known.groupby("pnns_groups_1")["sugars_100g"].agg(["mean", "median", "count"])
#print(result.round(1))

fv = known[known["pnns_groups_1"] == "Fruits and vegetables"]
top = fv.sort_values("sugars_100g", ascending=False)
#print(top[["product_name", "sugars_100g"]].head(15))
salt_result = known.groupby("pnns_groups_1")["salt_100g"].agg(["mean", "median", "count"])
#print(salt_result.round(2))

rated = df[df["nutriscore_grade"].notna()]
grade_result = rated.groupby("nutriscore_grade")[["sugars_100g", "salt_100g"]].median()
grade_result["products"] = rated.groupby("nutriscore_grade").size()
print(grade_result.round(2))
print(rated.groupby("nutriscore_grade")[["sugars_100g", "salt_100g"]].count())


grade_result["sugars_100g"].plot(kind="bar", rot=0)
plt.title("Median sugar per 100 g by Nutri-Score grade\n(rated products only)")
ax = grade_result["sugars_100g"].plot(kind="bar", rot=0)
ax.bar_label(ax.containers[0], fmt="%.1f")
plt.xlabel("Nutri-Score grade")
plt.ylabel("Sugar (g per 100 g)")
plt.tight_layout()
plt.savefig("sugar_by_grade.png")
plt.show()

big = result[result["count"] >= 100].sort_values("median")
ax2 = big["median"].plot(kind="barh")
ax2.bar_label(ax2.containers[0], fmt="%.1f")
plt.title("Median sugar per 100 g by food group\n(groups with 100+ products with a sugar value)")
plt.xlabel("Sugar (g per 100 g)")
plt.ylabel("")
plt.tight_layout()
plt.savefig("sugar_by_group.png")
plt.show()

big_salt = salt_result[salt_result["count"] >= 100].sort_values("median")
ax3 = big_salt["median"].plot(kind="barh")
ax3.bar_label(ax3.containers[0], fmt="%.2f")
plt.title("Median salt per 100 g by food group\n(groups with 100+ products with a salt value)")
plt.xlabel("Salt (g per 100 g)")
plt.ylabel("")
plt.xlim(0, 2)
plt.tight_layout()
plt.savefig("salt_by_group.png")
plt.show()

