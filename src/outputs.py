from pathlib import Path
import matplotlib.pyplot as plt
from IPython.display import display
import yaml

PROJECT_ROOT = Path.cwd().resolve()
FIGURES = PROJECT_ROOT / config["paths"]["figures"]
TABLES = PROJECT_ROOT / config["paths"]["tables"]

config = yaml.safe_load((PROJECT_ROOT / "config.yaml").read_text(encoding="utf-8"))

def save_figure(fig, name):
    fig.savefig(FIGURES / f"eda_{name}.png", dpi=160, bbox_inches="tight")
    plt.show()
    plt.close(fig)

def save_table(table, name):
    table.to_csv(TABLES / f"eda_{name}.csv", encoding="utf-8-sig")
    display(table)