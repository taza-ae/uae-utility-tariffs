# %% [markdown]
# # UAE utility tariffs: starter notebook
#
# Residential electricity and water tariffs of the seven emirates, each with its official page. Made by
# [Taza](https://taza.ae/).
#
# GitHub (bill function in Python and JavaScript): [taza-ae/uae-utility-tariffs](https://github.com/taza-ae/uae-utility-tariffs) ·
# Map of Dubai homes: [taza.ae](https://taza.ae/)
#
# *Information from public sources, not advice. A utility's own page and your own bill prevail.*

# %%
import glob

import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.max_colwidth", 90)
RELEASE = "v1.0.1"
RAW = f"https://raw.githubusercontent.com/taza-ae/uae-utility-tariffs/{RELEASE}"


def find(name, folder=""):
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    return hits[0] if hits else f"{RAW}/{folder}{name}"


tariffs = pd.read_csv(find("tariffs.csv"))
history = pd.read_csv(find("history.csv"))
homes = pd.read_csv(find("comparison.csv", "data/"))
tariffs[["id", "customer", "property", "value", "unit", "checked"]]

# %% [markdown]
# ## One home in every emirate
# A flat using 1,500 kWh and 20 cubic metres in a month.

# %%
flat = homes[homes.home == "flat_family"].copy()
flat["label"] = flat.emirate.str.replace("Ajman, Umm Al Quwain, Ras Al Khaimah, Fujairah", "Northern emirates") + ", " + flat.customer
flat = flat.set_index("label")[["electricity_aed", "water_aed", "vat_aed", "sewerage_aed"]]
flat = flat.loc[flat.sum(axis=1).sort_values().index]
ax = flat.plot.barh(stacked=True, figsize=(9, 4.5), color=["#1c8fb8", "#7fcfc0", "#b9c8d6", "#d0643b"], width=0.75)
ax.set_xlabel("AED a month")
ax.set_ylabel("")
ax.legend(["Electricity", "Water", "VAT on top", "Sewerage"], frameon=False)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.set_title("Source: Taza (https://taza.ae), uae-utility-tariffs", fontsize=9, loc="left")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## How Abu Dhabi's rates changed

# %%
history[history.id == "abudhabi.electricity.expatriate.flat"][["from", "to", "value", "unit"]]

# %% [markdown]
# Credit: **Source: Taza (https://taza.ae), uae-utility-tariffs**
