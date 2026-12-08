"""
Synthetic workforce data generator for a Power BI workforce dashboard.
Fictional organisation: "Glenmore Health Region" (not a real body).
Covers Jan 2024 - Oct 2026: WTE, approved posts, absence, starters/leavers, vacancies.

Run:  python generate_data.py   -> writes CSVs into ./data
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)

START, END = pd.Timestamp("2024-01-01"), pd.Timestamp("2026-10-31")
MONTHS = pd.date_range(START, END, freq="MS")
HOURS_PER_DAY = 7.5  # 37.5 hr week

# ---------------------------------------------------------------- dimensions
sites = pd.DataFrame([
    ("S01", "Glenmore University Hospital", "Acute Hospital", "Glenmore North"),
    ("S02", "Ashbury General Hospital", "Acute Hospital", "Glenmore South"),
    ("S03", "Riverside Community Services", "Community Services", "Glenmore North"),
    ("S04", "Lakeview Mental Health Services", "Mental Health", "Glenmore South"),
    ("S05", "Hillcrest Community Nursing Unit", "Older Persons", "Glenmore South"),
    ("S06", "Regional Corporate Office", "Corporate", "Glenmore North"),
], columns=["SiteID", "SiteName", "ServiceType", "Area"])

# HSE-style staff categories and grades: (code, name, category, prob_monthly_leave, abs_mult, wte_choices)
grades = pd.DataFrame([
    ("MD01", "Consultant",                        "Medical/Dental", 0.004, 0.6),
    ("MD02", "Registrar",                         "Medical/Dental", 0.020, 0.6),
    ("MD03", "Senior House Officer",              "Medical/Dental", 0.025, 0.7),
    ("NM01", "Director/Assistant Director of Nursing", "Nursing & Midwifery", 0.005, 0.8),
    ("NM02", "Clinical Nurse Manager",            "Nursing & Midwifery", 0.007, 0.9),
    ("NM03", "Staff Nurse",                       "Nursing & Midwifery", 0.011, 1.1),
    ("NM04", "Staff Midwife",                     "Nursing & Midwifery", 0.010, 1.1),
    ("HS01", "Physiotherapist",                   "Health & Social Care Professionals", 0.010, 0.8),
    ("HS02", "Occupational Therapist",            "Health & Social Care Professionals", 0.010, 0.8),
    ("HS03", "Social Worker",                     "Health & Social Care Professionals", 0.011, 0.9),
    ("HS04", "Radiographer",                      "Health & Social Care Professionals", 0.009, 0.8),
    ("MA01", "Grade VIII Manager",                "Management/Administrative", 0.005, 0.6),
    ("MA02", "Grade V Administrator",             "Management/Administrative", 0.007, 0.8),
    ("MA03", "Grade III Clerical Officer",        "Management/Administrative", 0.012, 1.0),
    ("GS01", "Porter",                            "General Support", 0.010, 1.4),
    ("GS02", "Catering Assistant",                "General Support", 0.013, 1.5),
    ("GS03", "Household Services",                "General Support", 0.013, 1.5),
    ("PC01", "Healthcare Assistant",              "Patient & Client Care", 0.013, 1.4),
    ("PC02", "Maternity Care Assistant",          "Patient & Client Care", 0.011, 1.3),
], columns=["GradeCode", "GradeName", "StaffCategory", "LeaveProb", "AbsMult"])

# departments and their grade mix (approved WTE per grade at Jan 2024)
dept_defs = {
    "S01": [("Emergency Department", {"MD01": 8, "MD02": 14, "MD03": 18, "NM02": 6, "NM03": 70, "PC01": 22, "MA03": 8, "GS01": 10}),
            ("Medicine", {"MD01": 14, "MD02": 16, "MD03": 20, "NM02": 10, "NM03": 120, "PC01": 40, "MA03": 10, "GS03": 18}),
            ("Surgery & Theatres", {"MD01": 16, "MD02": 18, "MD03": 16, "NM02": 9, "NM03": 95, "PC01": 25, "GS01": 14, "MA03": 6}),
            ("Maternity", {"MD01": 6, "MD02": 6, "NM02": 5, "NM04": 75, "PC02": 18, "MA03": 4}),
            ("Diagnostics", {"MD01": 6, "HS04": 34, "MA03": 6, "PC01": 4}),
            ("Therapies", {"HS01": 22, "HS02": 16, "HS03": 10, "MA03": 3}),
            ("Hospital Support Services", {"GS01": 20, "GS02": 30, "GS03": 45, "MA02": 4}),
            ("Hospital Management", {"NM01": 5, "MA01": 8, "MA02": 14, "MA03": 18})],
    "S02": [("Emergency Department", {"MD01": 4, "MD02": 8, "MD03": 10, "NM02": 4, "NM03": 42, "PC01": 14, "MA03": 5}),
            ("Medicine", {"MD01": 8, "MD02": 8, "MD03": 12, "NM02": 6, "NM03": 70, "PC01": 26, "GS03": 10}),
            ("Surgery & Theatres", {"MD01": 8, "MD02": 8, "MD03": 8, "NM02": 5, "NM03": 50, "PC01": 14, "GS01": 8}),
            ("Diagnostics & Therapies", {"HS04": 16, "HS01": 10, "HS02": 6, "MA03": 4}),
            ("Hospital Support Services", {"GS01": 10, "GS02": 16, "GS03": 24}),
            ("Hospital Management", {"NM01": 3, "MA01": 4, "MA02": 8, "MA03": 10})],
    "S03": [("Primary Care Teams", {"NM03": 45, "HS01": 14, "HS02": 12, "HS03": 10, "MA03": 10}),
            ("Disability Services", {"NM03": 20, "HS03": 8, "HS02": 6, "PC01": 40, "MA03": 4}),
            ("Community Admin", {"MA01": 3, "MA02": 8, "MA03": 14})],
    "S04": [("Acute Mental Health Unit", {"MD01": 4, "MD02": 4, "NM02": 5, "NM03": 55, "PC01": 12, "MA03": 4}),
            ("Community Mental Health Teams", {"MD01": 5, "NM03": 25, "HS03": 12, "HS02": 6, "MA03": 6})],
    "S05": [("Residential Care", {"NM01": 1, "NM02": 4, "NM03": 30, "PC01": 60, "GS02": 8, "GS03": 12}),
            ("Day Services", {"NM03": 6, "PC01": 12, "HS01": 3, "HS02": 3})],
    "S06": [("HR", {"MA01": 5, "MA02": 12, "MA03": 14}),
            ("Finance", {"MA01": 5, "MA02": 10, "MA03": 12}),
            ("ICT", {"MA01": 4, "MA02": 10, "MA03": 6}),
            ("Executive Management", {"MA01": 6, "MA02": 4})],
}
depts, cells = [], []
for site, dl in dept_defs.items():
    for i, (dname, mix) in enumerate(dl, 1):
        did = f"{site}-D{i:02d}"
        depts.append((did, site, dname))
        for g, w in mix.items():
            cells.append((did, g, w))
depts = pd.DataFrame(depts, columns=["DeptID", "SiteID", "DepartmentName"])
grade_idx = grades.set_index("GradeCode")

# ---------------------------------------------------------------- posts (approved establishment)
posts = []
pid = 0
def add_posts(did, g, n, start):
    global pid
    for _ in range(n):
        pid += 1
        wte = 1.0 if rng.random() < 0.82 else rng.choice([0.5, 0.6, 0.8])
        posts.append(dict(PostID=f"P{pid:05d}", DeptID=did, GradeCode=g, PostWTE=wte,
                          ApprovedFrom=start, ApprovedTo=pd.NaT))
for did, g, n in cells:
    add_posts(did, g, n, START)
# development funding: new posts approved Jan 2025 and Jan 2026
for when, share in [(pd.Timestamp("2025-01-01"), 0.035), (pd.Timestamp("2026-01-01"), 0.025)]:
    for did, g, n in cells:
        k = rng.binomial(n, share)
        if k:
            add_posts(did, g, k, when)
posts = pd.DataFrame(posts)
# some posts suppressed (removed) in mid-2025 cost containment
sup = posts[(posts.ApprovedFrom == START)].sample(frac=0.012, random_state=1).index
posts.loc[sup, "ApprovedTo"] = pd.Timestamp("2025-06-30")

# ---------------------------------------------------------------- employees & simulation
first = ["Aoife", "Ciara", "Niamh", "Sinead", "Emma", "Sarah", "Mary", "Grace", "Priya", "Ana",
         "Sean", "Conor", "Ciaran", "Patrick", "John", "Mark", "David", "Rahul", "Tomasz", "Liam"]
emps, movements, vacancies, assign = [], [], [], {}
eid = vid = 0

def new_employee(post, start, contract="Permanent"):
    global eid
    eid += 1
    e = f"E{eid:05d}"
    age = int(np.clip(rng.normal(41, 10), 21, 66))
    emps.append(dict(EmployeeID=e, Gender=rng.choice(["Female", "Male"], p=[0.78, 0.22]),
                     AgeAtStart=age, ContractType=contract, PostID=post["PostID"],
                     DeptID=post["DeptID"], GradeCode=post["GradeCode"],
                     WTE=post["PostWTE"], StartDate=start, LeaveDate=pd.NaT, LeaveReason=None))
    return e

TTF_MULT = {"Medical/Dental": 1.7, "Health & Social Care Professionals": 1.35,
            "Nursing & Midwifery": 1.15, "Management/Administrative": 0.75,
            "General Support": 0.6, "Patient & Client Care": 0.8}

def time_to_fill(month, grade=None):
    base = rng.lognormal(np.log(95), 0.45)          # ~95 day median
    if grade is not None:
        base *= TTF_MULT[grade_idx.loc[grade, "StaffCategory"]]
        if grade == "MD01":
            base *= 1.4                              # consultant posts slowest
    if pd.Timestamp("2024-01-01") <= month <= pd.Timestamp("2024-09-30"):
        base *= 1.6                                  # recruitment controls period
    return int(base)

post_rows = posts.to_dict("records")
post_by_id = {p["PostID"]: p for p in post_rows}
# initial fill: ~93% of Jan-2024 posts occupied, pre-existing staff
for p in post_rows:
    if p["ApprovedFrom"] == START and rng.random() < 0.93:
        sd = START - pd.Timedelta(days=int(rng.exponential(2500)) + 1)
        assign[p["PostID"]] = new_employee(p, sd)
emp_map = {e["EmployeeID"]: e for e in emps}

def open_vacancy(p, opened, reason):
    global vid
    vid += 1
    approve = opened + pd.Timedelta(days=int(rng.integers(5, 35)))
    ttf = time_to_fill(opened, p["GradeCode"])
    cancelled = rng.random() < 0.07
    fill = approve + pd.Timedelta(days=ttf)
    vacancies.append(dict(VacancyID=f"V{vid:05d}", PostID=p["PostID"], DeptID=p["DeptID"],
                          GradeCode=p["GradeCode"], VacancyWTE=p["PostWTE"], Reason=reason,
                          DateOpened=opened, DateApprovedToRecruit=approve,
                          DateAdvertised=approve + pd.Timedelta(days=int(rng.integers(7, 30))),
                          PlannedFillDate=fill, Cancelled=cancelled,
                          DateClosed=pd.NaT, Outcome=None))

# vacancies for initially-unfilled posts
for p in post_rows:
    if p["ApprovedFrom"] == START and p["PostID"] not in assign:
        open_vacancy(p, START - pd.Timedelta(days=int(rng.integers(10, 120))), "Existing vacancy")

leave_reasons = ["Resignation", "Retirement", "End of contract", "Transfer to other health body",
                 "Career break", "Dismissal", "Death in service"]
leave_p = [0.55, 0.17, 0.12, 0.10, 0.04, 0.015, 0.005]
temp_cover = []  # employees over establishment

for m in MONTHS:
    m_end = m + pd.offsets.MonthEnd(0)
    days = (m_end - m).days + 1
    # new development posts open vacancies
    for p in post_rows:
        if p["ApprovedFrom"] == m and m > START:
            open_vacancy(p, m, "New development post")
    # leavers
    for postid, e in list(assign.items()):
        emp = emp_map[e]
        p = post_by_id[postid]
        prob = grade_idx.loc[p["GradeCode"], "LeaveProb"]
        if m.month in (6, 7, 8) and p["GradeCode"].startswith("MD0") and p["GradeCode"] != "MD01":
            prob *= 4  # NCHD changeover in July
        if emp["AgeAtStart"] + (m.year - emp["StartDate"].year) >= 65:
            prob = max(prob, 0.15)
        suppressed = pd.notna(p["ApprovedTo"]) and p["ApprovedTo"] < m_end and p["ApprovedTo"] >= m
        if rng.random() < prob or suppressed:
            ld = m + pd.Timedelta(days=int(rng.integers(0, days)))
            emp["LeaveDate"] = ld
            emp["LeaveReason"] = "Post suppressed / redeployed" if suppressed else rng.choice(leave_reasons, p=leave_p)
            if emp["LeaveReason"] == "Retirement" and emp["AgeAtStart"] < 55:
                emp["AgeAtStart"] = int(rng.integers(58, 66))
            del assign[postid]
            if not suppressed:
                open_vacancy(p, ld + pd.Timedelta(days=int(rng.integers(0, 20))), "Replacement")
    # temp cover leavers
    for e in list(temp_cover):
        if rng.random() < 0.06:
            emp_map[e]["LeaveDate"] = m + pd.Timedelta(days=int(rng.integers(0, days)))
            emp_map[e]["LeaveReason"] = "End of contract"
            temp_cover.remove(e)
    # fill vacancies
    for v in vacancies:
        if v["Outcome"] is None and v["PlannedFillDate"] <= m_end:
            p = post_by_id[v["PostID"]]
            post_live = pd.isna(p["ApprovedTo"]) or p["ApprovedTo"] >= v["PlannedFillDate"]
            if v["Cancelled"] or not post_live:
                v["Outcome"], v["DateClosed"] = "Withdrawn", v["PlannedFillDate"]
            elif v["PostID"] not in assign:
                contract = "Temporary" if rng.random() < 0.15 else "Permanent"
                e = new_employee(p, v["PlannedFillDate"], contract)
                emp_map[e] = emps[-1]
                emps[-1]["AgeAtStart"] = int(np.clip(rng.normal(32, 8), 21, 60))
                emps[-1]["VacancyID"] = v["VacancyID"]
                assign[v["PostID"]] = e
                v["Outcome"], v["DateClosed"] = "Filled", v["PlannedFillDate"]
            else:
                v["Outcome"], v["DateClosed"] = "Withdrawn", v["PlannedFillDate"]
    # temporary cover above establishment (pressure in winter, ED/Medicine)
    if m.month in (12, 1, 2) or rng.random() < 0.3:
        for _ in range(int(rng.integers(2, 8))):
            p = post_by_id[rng.choice([q["PostID"] for q in post_rows
                                       if q["DeptID"].endswith(("D01", "D02")) and q["GradeCode"] in ("NM03", "PC01")])]
            fake = dict(p, PostID=None)
            e = new_employee(fake, m + pd.Timedelta(days=int(rng.integers(0, days))), "Temporary")
            emp_map[e] = emps[-1]
            temp_cover.append(e)

emp_df = pd.DataFrame(emps)
emp_df["FullName"] = [f"{rng.choice(first)} {chr(65 + i % 26)}." for i in range(len(emp_df))]
emp_df["IsOverEstablishment"] = emp_df["PostID"].isna()
vac_df = pd.DataFrame(vacancies).drop(columns=["Cancelled"])
vac_df.loc[vac_df["DateClosed"] > END, ["DateClosed", "Outcome"]] = [pd.NaT, None]
vac_df["Outcome"] = vac_df["Outcome"].fillna("Open")
emp_df.loc[emp_df["StartDate"] > END, "StartDate"] = pd.NaT
emp_df = emp_df[emp_df["StartDate"].notna()]
emp_df.loc[emp_df["LeaveDate"] > END, ["LeaveDate", "LeaveReason"]] = [pd.NaT, None]

# ---------------------------------------------------------------- monthly WTE snapshot (as at month end)
snap = []
for m in MONTHS:
    me = m + pd.offsets.MonthEnd(0)
    act = emp_df[(emp_df.StartDate <= me) & (emp_df.LeaveDate.isna() | (emp_df.LeaveDate > me))]
    t = act[["EmployeeID", "DeptID", "GradeCode", "WTE", "ContractType", "IsOverEstablishment"]].copy()
    t.insert(0, "MonthEnd", me.date())
    snap.append(t)
snap = pd.concat(snap)
snap["Headcount"] = 1

# ---------------------------------------------------------------- approved posts monthly
appr = []
for m in MONTHS:
    me = m + pd.offsets.MonthEnd(0)
    live = posts[(posts.ApprovedFrom <= me) & (posts.ApprovedTo.isna() | (posts.ApprovedTo >= me))]
    g = live.groupby(["DeptID", "GradeCode"], as_index=False).agg(ApprovedWTE=("PostWTE", "sum"),
                                                                  ApprovedPosts=("PostID", "count"))
    g.insert(0, "MonthEnd", me.date())
    appr.append(g)
appr = pd.concat(appr)

# ---------------------------------------------------------------- absence (per employee per month)
season = {1: 1.35, 2: 1.25, 3: 1.1, 4: 0.95, 5: 0.9, 6: 0.85, 7: 0.8, 8: 0.8, 9: 0.9, 10: 1.0, 11: 1.15, 12: 1.3}
reasons_short = ["Respiratory / cold & flu", "Gastrointestinal", "Headache / migraine", "Other short-term illness"]
reasons_long = ["Musculoskeletal", "Mental health / stress", "Surgery / hospital treatment", "Other long-term illness"]
abs_rows, long_ongoing = [], {}
# staff already on long-term leave at the start of the period
for e in snap[snap.MonthEnd == snap.MonthEnd.min()].EmployeeID.sample(frac=0.025, random_state=7):
    long_ongoing[e] = (int(rng.integers(10, 90)), rng.choice(reasons_long, p=[.35, .35, .2, .1]))
snap_m = snap.merge(grades[["GradeCode", "AbsMult"]], on="GradeCode")
for me, grp in snap_m.groupby("MonthEnd"):
    me = pd.Timestamp(me); ms = me.replace(day=1)
    wdays = np.busday_count(ms.date(), (me + pd.Timedelta(days=1)).date())
    sf = season[me.month]
    for r in grp.itertuples():
        # continuing long-term absence
        if r.EmployeeID in long_ongoing:
            left, reason = long_ongoing[r.EmployeeID]
            d = min(left, wdays)
            abs_rows.append((ms.date(), r.EmployeeID, r.DeptID, r.GradeCode, "Long-term (>28 days)", reason, "Certified", d, d * HOURS_PER_DAY * r.WTE))
            if left - d > 0: long_ongoing[r.EmployeeID] = (left - d, reason)
            else: del long_ongoing[r.EmployeeID]
            continue
        p_short = 0.16 * r.AbsMult * sf
        if rng.random() < p_short:
            d = int(rng.choice([1, 1, 2, 2, 3, 4, 5, 7, 10, 14], p=[.25, .1, .2, .1, .1, .08, .07, .05, .03, .02]))
            cert = "Self-certified" if d <= 2 else "Certified"
            cat = "Short-term (1-3 days)" if d <= 3 else "Medium-term (4-28 days)"
            abs_rows.append((ms.date(), r.EmployeeID, r.DeptID, r.GradeCode, cat, rng.choice(reasons_short),
                             cert, d, d * HOURS_PER_DAY * r.WTE))
        if rng.random() < 0.0075 * r.AbsMult:
            total = int(rng.integers(25, 140)); reason = rng.choice(reasons_long, p=[.35, .35, .2, .1])
            d = min(total, int(rng.integers(3, wdays)))
            abs_rows.append((ms.date(), r.EmployeeID, r.DeptID, r.GradeCode, "Long-term (>28 days)", reason,
                             "Certified", d, d * HOURS_PER_DAY * r.WTE))
            long_ongoing[r.EmployeeID] = (total - d, reason)
absence = pd.DataFrame(abs_rows, columns=["MonthStart", "EmployeeID", "DeptID", "GradeCode", "AbsenceDuration",
                                          "AbsenceReason", "Certification", "WorkingDaysLost", "HoursLost"])

# contracted hours available per employee-month (denominator for absence rate)
wd = {pd.Timestamp(me): np.busday_count(pd.Timestamp(me).replace(day=1).date(),
                                        (pd.Timestamp(me) + pd.Timedelta(days=1)).date())
      for me in snap.MonthEnd.unique()}
snap["ContractedHours"] = [wd[pd.Timestamp(x)] * HOURS_PER_DAY * w for x, w in zip(snap.MonthEnd, snap.WTE)]

# ---------------------------------------------------------------- starters & leavers fact
st = emp_df[emp_df.StartDate >= START][["EmployeeID", "StartDate", "DeptID", "GradeCode", "WTE", "ContractType"]]
st = st.rename(columns={"StartDate": "MovementDate"}).assign(MovementType="Starter", Reason="New hire")
lv = emp_df[emp_df.LeaveDate.notna()][["EmployeeID", "LeaveDate", "DeptID", "GradeCode", "WTE", "ContractType", "LeaveReason"]]
lv = lv.rename(columns={"LeaveDate": "MovementDate", "LeaveReason": "Reason"}).assign(MovementType="Leaver")
mov = pd.concat([st, lv]).sort_values("MovementDate")
mov["Headcount"] = 1
mov["IsVoluntary"] = mov["Reason"].isin(["Resignation", "Career break", "Transfer to other health body"])

# ---------------------------------------------------------------- date dimension (daily)
dates = pd.DataFrame({"Date": pd.date_range("2023-01-01", "2026-12-31")})
dates["Year"] = dates.Date.dt.year
dates["MonthNum"] = dates.Date.dt.month
dates["MonthName"] = dates.Date.dt.strftime("%b")
dates["YearMonth"] = dates.Date.dt.strftime("%Y-%m")
dates["MonthStart"] = dates.Date.dt.to_period("M").dt.start_time.dt.date
dates["MonthEnd"] = (dates.Date + pd.offsets.MonthEnd(0)).dt.date
dates["Quarter"] = "Q" + dates.Date.dt.quarter.astype(str)
dates["IsWorkingDay"] = dates.Date.dt.weekday < 5
dates["Date"] = dates.Date.dt.date

# ---------------------------------------------------------------- write
def d(df, cols):
    for c in cols:
        df[c] = pd.to_datetime(df[c]).dt.date
    return df
emp_out = emp_df.drop(columns=["AgeAtStart"]).assign(AgeBand=pd.cut(emp_df.AgeAtStart, [0, 29, 39, 49, 59, 99],
                                                     labels=["<30", "30-39", "40-49", "50-59", "60+"]))
emp_out = d(emp_out, ["StartDate", "LeaveDate"])
vac_df = d(vac_df, ["DateOpened", "DateApprovedToRecruit", "DateAdvertised", "PlannedFillDate", "DateClosed"])
vac_df = vac_df.drop(columns=["PlannedFillDate"])
vac_df["DaysToFill"] = [(c - o).days if pd.notna(c) and r == "Filled" else None
                        for c, o, r in zip(vac_df.DateClosed, vac_df.DateOpened, vac_df.Outcome)]
posts_out = d(posts.copy(), ["ApprovedFrom", "ApprovedTo"])
mov = d(mov, ["MovementDate"])

files = {
    "DimDate.csv": dates, "DimSite.csv": sites, "DimDepartment.csv": depts,
    "DimGrade.csv": grades.drop(columns=["LeaveProb", "AbsMult"]),
    "DimEmployee.csv": emp_out[["EmployeeID", "FullName", "Gender", "AgeBand", "ContractType", "StartDate",
                                "LeaveDate", "LeaveReason", "IsOverEstablishment"]],
    "DimPost.csv": posts_out,
    "FactWorkforceMonthly.csv": snap, "FactApprovedPosts.csv": appr, "FactAbsence.csv": absence,
    "FactMovements.csv": mov, "FactVacancies.csv": vac_df,
}
for name, df in files.items():
    df.to_csv(OUT / name, index=False)
    print(f"{name:28s} {len(df):>8,} rows")
