import json, os, time, urllib.request
from pathlib import Path

API = "https://vtuapi.internyet.in/api/v2/internships"
PAGE = "https://vtu.internyet.in/internships/"
TYPES = ("free", "stip")             # edit to change the filter
STATE = Path("seen.json")

def get(page):
    req = urllib.request.Request(f"{API}?page={page}&sort_by=latest",
          headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception:
            if attempt == 2:
                raise
            time.sleep(5)

def find_items(node):
    """Find the internship list wherever it sits in the response."""
    if isinstance(node, list):
        if node and all(isinstance(x, dict) and "id" in x for x in node) \
                and ("slug" in node[0] or "title" in node[0]):
            return node
        children = node
    elif isinstance(node, dict):
        children = node.values()
    else:
        return []
    for child in children:
        found = find_items(child)
        if found:
            return found
    return []

def fetch_all():
    items = {}
    for page in range(1, 1001):
        new = [i for i in find_items(get(page)) if str(i["id"]) not in items]
        if not new:
            break
        items.update({str(i["id"]): i for i in new})
        time.sleep(0.5)
    return items

def kind(item):
    return str(item.get("type", "")).strip().lower()

def notify(text):
    req = urllib.request.Request(f"https://ntfy.sh/{os.environ['NTFY_TOPIC']}",
          data=text.encode(), headers={"Title": "New VTU internships", "Priority": "high"})
    urllib.request.urlopen(req, timeout=30).close()

def describe(i):
    company = i.get("company")
    company = company.get("name", "") if isinstance(company, dict) else ""
    name = i.get("title") or i.get("name") or i.get("slug")
    return f"[{kind(i).title()}] {name} - {company}\n{PAGE}{i.get('slug', '')}"

def main():
    items = fetch_all()
    if not items:
        raise SystemExit("No internships returned: the API may have changed.")
    matches = {k: v for k, v in items.items() if any(t in kind(v) for t in TYPES)}
    print("Types on site:", sorted({kind(v) for v in items.values()}))
    print(f"Fetched {len(items)}, matched {len(matches)}")
    if not matches:
        print("Sample record:", json.dumps(next(iter(items.values())))[:2000])
        raise SystemExit("Nothing matched: check the type field.")

    first_run = not STATE.exists()
    seen = set() if first_run else set(json.loads(STATE.read_text()))
    if first_run:
        notify(f"Monitor is live. Tracking {len(matches)} existing internships.")
        seen.update(matches)
    else:
        new = [k for k in matches if k not in seen]
        for n in range(0, len(new), 8):
            batch = new[n:n + 8]
            notify("\n\n".join(describe(matches[k]) for k in batch))
            seen.update(batch)
            STATE.write_text(json.dumps(sorted(seen)))
        print(f"New: {len(new)}")
    STATE.write_text(json.dumps(sorted(seen)))

if __name__ == "__main__":
    main()
