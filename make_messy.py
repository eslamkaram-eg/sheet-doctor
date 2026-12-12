#!/usr/bin/env python3
"""Generate a realistic messy lead sheet with a known, reproducible defect budget."""
import csv, random, datetime

random.seed(20261212)
FIRST = ["Ahmed","Mohamed","Mahmoud","Sara","Nour","Hoda","Youssef","Mona","Khaled","Dina","Ali","Rana"]
LAST  = ["Hassan","Ibrahim","Fathy","El-Sayed","Abdelaziz","Mostafa","Kamel","Sami","Fouad","Rashad"]
CO = ["Nile Freight","Delta Logistics","Cairo Cargo","Red Sea Shipping","Alex Trans","Giza Movers",
      "Suez Lines","Mansoura Express","Tanta Traders","Aswan Air Cargo"]
CITY = ["Cairo","Alexandria","Giza","Port Said","Suez","Damietta","Tanta","Aswan"]
SVC = ["Air","Sea","Road","Customs"]

rows = []
for i in range(2000):
    fn, ln = random.choice(FIRST), random.choice(LAST)
    name = f"{fn} {ln}"
    phone = "01" + random.choice(["0","1","2","5"]) + "".join(random.choice("0123456789") for _ in range(8))
    fmt = random.random()
    if fmt < 0.15: phone = "+20" + phone[1:]
    elif fmt < 0.25: phone = phone[:4] + " " + phone[4:7] + " " + phone[7:]
    elif fmt < 0.30: phone = "0020" + phone[1:]
    email = f"{fn.lower()}.{ln.lower().replace('-','')}@{random.choice(['gmail.com','yahoo.com','company.com.eg'])}"
    if random.random() < 0.06: email = email.replace("@", " at ")
    d = datetime.date(2026, 11, 1) + datetime.timedelta(days=random.randint(0, 40))
    dfmt = random.random()
    if dfmt < 0.5: date = d.isoformat()
    elif dfmt < 0.8: date = d.strftime("%d/%m/%Y")
    else: date = d.strftime("%d-%b-%Y")
    weight = round(random.uniform(0.5, 2400), 2)
    if random.random() < 0.05: weight = ""
    row = {"name": name, "phone": phone, "email": email, "company": random.choice(CO),
           "city": random.choice(CITY), "service": random.choice(SVC),
           "weight_kg": weight, "requested_on": date}
    rows.append(row)

# inject defects with known counts
dup = 0
for _ in range(180):                      # exact duplicates
    rows.append(dict(random.choice(rows))); dup += 1

extra_dup_key = 0
for _ in range(70):                       # same person, different formatting
    base = dict(random.choice(rows))
    base["phone"] = base["phone"].replace("+20", "0", 1) if base["phone"].startswith("+20") else base["phone"]
    base["name"] = base["name"].upper()
    rows.append(base); extra_dup_key += 1

for _ in range(90):                       # whitespace noise
    r = dict(random.choice(rows)); r["name"] = "  " + r["name"] + " "; r["city"] = r["city"] + " "; rows.append(r)

random.shuffle(rows)
with open("messy_leads.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

print(f"rows_written={len(rows)} exact_dups={dup} reformat_dups={extra_dup_key} whitespace_noise=90")
