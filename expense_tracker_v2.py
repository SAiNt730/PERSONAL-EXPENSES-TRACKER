"""
Personal Expense Tracker v2
============================
Run:  python expense_tracker_v2.py
Data: expenses.json  (auto-created next to the script)
"""

import json, csv, os, sys
from datetime import datetime
from collections import defaultdict

DATA_FILE = "expenses.json"

CATEGORIES = [
    "Food & Dining", "Transport", "Shopping", "Entertainment",
    "Health & Medical", "Bills & Utilities", "Education", "Savings", "Other",
]

CAT_ICONS = {
    "Food & Dining": "🍽", "Transport": "🚕", "Shopping": "🛍",
    "Entertainment": "🎬", "Health & Medical": "💊", "Bills & Utilities": "💡",
    "Education": "📚", "Savings": "💰", "Other": "📦",
}

# ── colours (ANSI) ────────────────────────────────────────────────────────────
R = "\033[0m"
BOLD = "\033[1m"
DIM  = "\033[2m"
PURPLE = "\033[35m"; CYAN = "\033[36m"; GREEN = "\033[32m"
YELLOW = "\033[33m"; RED  = "\033[31m"; WHITE = "\033[97m"

def clr(text, *codes): return "".join(codes) + str(text) + R

# ── persistence ───────────────────────────────────────────────────────────────
def load():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE) as f:
        return json.load(f)

def dump(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def next_id(data):
    return max((e["id"] for e in data), default=0) + 1

# ── input helpers ─────────────────────────────────────────────────────────────
def ask(prompt, default=None):
    try:
        val = input(f"  {prompt}").strip()
        return val if val else default
    except (KeyboardInterrupt, EOFError):
        print(); sys.exit()

def ask_amount(prompt="Amount (₦): "):
    while True:
        raw = ask(prompt)
        try:
            v = float(raw or 0)
            if v > 0: return round(v, 2)
        except ValueError: pass
        print(clr("  ⚠  Enter a positive number.", YELLOW))

def ask_date(prompt="Date (YYYY-MM-DD) [Enter = today]: "):
    while True:
        raw = ask(prompt, "")
        if not raw:
            return datetime.today().strftime("%Y-%m-%d")
        try:
            datetime.strptime(raw, "%Y-%m-%d"); return raw
        except ValueError:
            print(clr("  ⚠  Use YYYY-MM-DD, e.g. 2025-06-15", YELLOW))

def ask_category():
    print()
    for i, c in enumerate(CATEGORIES, 1):
        icon = CAT_ICONS.get(c, "")
        print(f"    {clr(f'{i:>2}', DIM)}. {icon} {c}")
    print()
    while True:
        raw = ask("Category [1-9]: ")
        try:
            idx = int(raw or 0) - 1
            if 0 <= idx < len(CATEGORIES):
                return CATEGORIES[idx]
        except ValueError: pass
        print(clr("  ⚠  Enter a number 1–9.", YELLOW))

def ask_id(data, action="select"):
    raw = ask(f"Expense ID to {action}: ")
    try:
        eid = int(raw or 0)
        for e in data:
            if e["id"] == eid: return e
    except ValueError: pass
    print(clr(f"  ⚠  No expense with that ID.", YELLOW))
    return None

# ── display ───────────────────────────────────────────────────────────────────
def money(n): return f"₦{n:,.2f}"

def header(title):
    w = 62
    print()
    print(clr("─" * w, PURPLE))
    print(clr(f"  {title}", BOLD + WHITE))
    print(clr("─" * w, PURPLE))

def print_row(e):
    icon = CAT_ICONS.get(e["category"], "📦")
    print(
        f"  {clr(f'[{e[\"id\"]:>4}]', DIM)}  "
        f"{e['date']}  "
        f"{icon} {e['category']:<18}  "
        f"{clr(money(e['amount']):>12, GREEN)}  "
        f"{e['description']}"
    )

def table_header():
    print(f"\n  {'ID':>4}   {'Date':<10}  {'Category':<21}  {'Amount':>12}  Description")
    print("  " + clr("─" * 72, DIM))

# ── features ──────────────────────────────────────────────────────────────────
def add(data):
    header("Add expense")
    desc   = ask("Description: ")
    if not desc: print(clr("  ⚠  Skipped — no description.", YELLOW)); return
    amount = ask_amount()
    cat    = ask_category()
    date   = ask_date()
    e = {"id": next_id(data), "date": date, "description": desc,
         "amount": amount, "category": cat}
    data.append(e)
    dump(data)
    print(clr(f"\n  ✅  Saved! (ID {e['id']})", GREEN))

def view(data):
    header("All expenses")
    if not data: print("  No expenses yet."); return
    table_header()
    for e in sorted(data, key=lambda x: x["date"], reverse=True):
        print_row(e)
    total = sum(e["amount"] for e in data)
    print(f"\n  {'Total':>45}  {clr(money(total), BOLD + GREEN)}")

def total_summary(data):
    header("Spending overview")
    if not data: print("  No data yet."); return
    total = sum(e["amount"] for e in data)
    count = len(data)
    avg   = total / count
    dates = sorted(e["date"] for e in data)
    print(f"\n  Total spent   : {clr(money(total), BOLD+GREEN)}")
    print(f"  Expenses      : {count}")
    print(f"  Average       : {money(avg)}")
    print(f"  Period        : {dates[0]}  →  {dates[-1]}")

def edit(data):
    header("Edit expense")
    view(data)
    e = ask_id(data, "edit"); 
    if not e: return
    print(f"\n  Editing ID {e['id']} — press Enter to keep current value\n")
    nd = ask(f"Description [{e['description']}]: ", e["description"])
    na = ask(f"Amount      [₦{e['amount']}]: ", "")
    print(f"  Current category: {e['category']}")
    cc = ask("Change category? (y/N): ", "n")
    ndt= ask(f"Date        [{e['date']}]: ", e["date"])
    e["description"] = nd
    if na:
        try:
            v = float(na)
            if v > 0: e["amount"] = round(v, 2)
        except ValueError: pass
    if cc.lower() == "y": e["category"] = ask_category()
    try:
        datetime.strptime(ndt, "%Y-%m-%d"); e["date"] = ndt
    except ValueError: pass
    dump(data)
    print(clr(f"\n  ✅  Updated ID {e['id']}.", GREEN))

def delete(data):
    header("Delete expense")
    view(data)
    e = ask_id(data, "delete")
    if not e: return
    if ask(f"  Delete '{e['description']}' ({money(e['amount'])})? (y/N): ", "n").lower() == "y":
        data.remove(e); dump(data)
        print(clr(f"\n  ✅  Deleted.", GREEN))
    else:
        print("  ↩  Cancelled.")

def monthly(data):
    header("Monthly summary")
    if not data: print("  No data."); return
    by_m = defaultdict(list)
    for e in data: by_m[e["date"][:7]].append(e)
    for m in sorted(by_m, reverse=True):
        items = by_m[m]; t = sum(i["amount"] for i in items)
        by_c  = defaultdict(float)
        for i in items: by_c[i["category"]] += i["amount"]
        print(f"\n  {clr(m, BOLD+CYAN)}   {len(items)} expenses   Total: {clr(money(t), GREEN)}")
        print("  " + clr("─" * 52, DIM))
        for cat, amt in sorted(by_c.items(), key=lambda x: -x[1]):
            bar = "█" * int(amt / t * 24)
            icon = CAT_ICONS.get(cat, "")
            print(f"  {icon} {cat:<20}  {money(amt):>12}  {clr(bar, PURPLE)}")

def by_category(data):
    header("Category breakdown")
    if not data: print("  No data."); return
    by_c = defaultdict(float)
    for e in data: by_c[e["category"]] += e["amount"]
    grand = sum(by_c.values())
    print(f"\n  Grand total: {clr(money(grand), BOLD+GREEN)}\n")
    print(f"  {'Category':<22}  {'Amount':>12}  {'Share':>7}  Bar")
    print("  " + clr("─" * 58, DIM))
    for cat, amt in sorted(by_c.items(), key=lambda x: -x[1]):
        pct = amt / grand * 100
        bar = "█" * int(pct / 4)
        icon = CAT_ICONS.get(cat, "")
        print(f"  {icon} {cat:<20}  {money(amt):>12}  {pct:>5.1f}%  {clr(bar, PURPLE)}")

def search(data):
    header("Search")
    if not data: print("  No data."); return
    q = ask("Keyword (description / category): ", "").lower()
    if not q: return
    res = [e for e in data if q in e["description"].lower() or q in e["category"].lower()]
    if not res: print(f"  No results for '{q}'."); return
    table_header()
    for e in res: print_row(e)
    print(f"\n  {len(res)} result(s).")

def export(data):
    header("Export to CSV")
    if not data: print("  No data."); return
    fn = ask("Filename [expenses.csv]: ", "expenses.csv")
    if not fn.endswith(".csv"): fn += ".csv"
    with open(fn, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id","date","category","amount","description"])
        w.writeheader()
        for e in sorted(data, key=lambda x: x["date"]): w.writerow(e)
    print(clr(f"\n  ✅  {len(data)} records → '{fn}'", GREEN))

# ── menu ──────────────────────────────────────────────────────────────────────
MENU = f"""
{PURPLE}╔══════════════════════════════════════════╗
║  {WHITE}{BOLD}💰  Personal Expense Tracker  v2{R}{PURPLE}         ║
╚══════════════════════════════════════════╝{R}

  {clr('1', CYAN)}. Add expense        {clr('6', CYAN)}. Category breakdown
  {clr('2', CYAN)}. View all           {clr('7', CYAN)}. Total & overview
  {clr('3', CYAN)}. Edit expense       {clr('8', CYAN)}. Search
  {clr('4', CYAN)}. Delete expense     {clr('9', CYAN)}. Export CSV
  {clr('5', CYAN)}. Monthly summary    {clr('0', CYAN)}. Quit

"""

def main():
    data = load()
    while True:
        print(MENU)
        choice = ask("Choose [0-9]: ", "")
        dispatch = {
            "1": add, "2": view, "3": edit, "4": delete,
            "5": monthly, "6": by_category, "7": total_summary,
            "8": search, "9": export,
        }
        if choice == "0":
            print(clr("\n  Goodbye! 👋\n", GREEN)); break
        elif choice in dispatch:
            dispatch[choice](data)
        else:
            print(clr("  ⚠  Invalid option.", YELLOW))
        ask("Press Enter to continue...")

if __name__ == "__main__":
    main()
