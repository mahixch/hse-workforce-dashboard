# HSE-Style Workforce Dashboard (Power BI)

A monthly workforce reporting dashboard of the kind an HR or workforce planning team in a health service produces each month. It covers **WTE in post vs approved posts, absence, starters and leavers, and vacancies**, broken down by site, department, staff category and grade.

> **All data is synthetic.** It was generated with Python for a fictional organisation, *Glenmore Health Region*. It contains no real people or employer data.

![Executive Summary](images/01-executive-summary.png)

---

## Highlights

- **Star schema** with 5 fact tables and 6 dimensions, covering Jan 2024 to Oct 2026 (about 2,900 employees, 61,000+ monthly snapshot rows).
- **50+ DAX measures**, including snapshot-aware WTE, hours-weighted absence rate, rolling 12-month turnover, and open-vacancy logic that uses inactive relationships.
- **Five report pages** that follow the structure of a monthly employment report, with synced slicers.
- **Department drill-through** that shows the key KPIs and the WTE trend for any single department.
- **Report-page tooltip** on the WTE trend, showing the staff-category breakdown for the month you hover over.
- **Row-level security**: Glenmore North and Glenmore South roles, so area managers see only their own sites.
- **Dynamic "What changed this month?" narrative** written in DAX, which updates with every slicer.
- **Data-quality reconciliation**: the *Unexplained Gap WTE* measure checks that approved WTE equals staff in post plus open vacancies.

---

## Report pages

### 1. Executive Summary
Headline KPIs, WTE against approved posts over time, absence rate by staff category, and a staff-category matrix with month-on-month, since-December and year-on-year change. The narrative line summarises the latest month in plain English.

![Executive Summary](images/01-executive-summary.png)

### 2. WTE vs Approved Posts
Variance to approved posts by site and staff category (a diverging heatmap you can drill into department), and the gap by grade. KPIs include WTE over establishment and the unexplained reconciliation gap.

![WTE vs Approved Posts](images/02-wte-vs-approved.png)

### 3. Absence
Absence rate against the 4% target, with a rolling 12-month line. Also shows hours lost by absence duration, a staff category × site heatmap, and absence rate by department. KPIs: certified absence %, long-term share and working days lost.

![Absence](images/03-absence.png)

### 4. Starters & Leavers
Monthly starters, leavers and net movement, leavers by reason, rolling 12-month total and voluntary turnover, and turnover by grade (the summer NCHD changeover shows clearly in Registrar and SHO turnover).

![Starters & Leavers](images/04-starters-leavers.png)

### 5. Vacancies
Open vacancies and vacancy rate over time, vacancies opened, filled and withdrawn per month, vacancy age bands, and average days to fill by staff category.

![Vacancies](images/05-vacancies.png)

### 6. Department Detail (drill-through)
Right-click any department on another page and choose **Drill through → Department Detail**. The page shows that department's KPIs and its WTE trend against approved posts, under a title that names the department.

![Department drill-through](images/06-department-drillthrough.png)

---

## Data model

| Table | Grain |
|---|---|
| `FactWorkforceMonthly` | Employee × month-end snapshot (WTE, headcount, contracted hours) |
| `FactApprovedPosts` | Department × grade × month-end snapshot of approved WTE |
| `FactAbsence` | Employee × month × absence type (hours lost, working days lost) |
| `FactMovements` | One row per starter or leaver |
| `FactVacancies` | One row per vacancy (opened, advertised, closed, outcome, days to fill) |
| `DimDate`, `DimDepartment` (with site and area merged in), `DimGrade`, `DimEmployee`, `DimPost` | Dimensions |

`FactVacancies` has two **inactive** date relationships (DateOpened and DateClosed), which are switched on with `USERELATIONSHIP` for the "opened in period" and "filled in period" measures.

## Design decisions

- **Snapshot vs flow measures.** WTE, headcount and approved WTE are point-in-time figures, so they take the last month-end in context rather than summing across months. Starters, leavers and hours lost are flows, so they sum normally.
- **Absence rate = hours lost ÷ contracted hours.** Both parts add up correctly, so quarterly and yearly rates come out properly weighted. An average of monthly percentages would not.
- **Open vacancies are counted with date logic.** A vacancy is open across many months, so a simple relationship to one date would undercount it.
- **Turnover is blank past the end of the data**, so the rolling lines don't fall to zero in future months.
- **RLS on area.** The roles filter `DimDepartment[Area]`, and the filter flows down to every fact table through the department key.

---

## Repository contents

```
├── Workforce Dashboard.pbix     Power BI report
├── data/                        Synthetic CSV extracts (star schema)
├── scripts/generate_data.py     Seeded generator that rebuilds the CSVs
├── dax/DAX_Measures.dax         All measures, grouped by display folder
├── theme/workforce_theme.json   Report theme
├── docs/BUILD_GUIDE.md          Step-by-step guide to building it yourself
└── images/                      Screenshots
```

## How to open it

1. Download or clone this repository.
2. Open `Workforce Dashboard.pbix` in Power BI Desktop. It opens with the data already loaded.
3. To refresh from the CSVs, go to **Transform data → Data source settings** and point each source at your local `data/` folder.
4. **To test row-level security:** Modeling → **View as** → tick *Glenmore North* or *Glenmore South*.

### Regenerating the data

```bash
pip install pandas numpy
python scripts/generate_data.py
```

The generator is seeded, so it produces the same data each time. It builds in realistic patterns:
- a 2024 recruitment control that slows time to fill
- January development-funding posts
- a mid-2025 post suppression
- winter absence peaks
- the summer NCHD changeover
- longer time to fill for Medical/Dental posts

Change the seed or the parameters to try other scenarios.

---

## Tools

Power BI Desktop · DAX · Power Query · Python (pandas, NumPy)

## Author

**Mahi Chauhan** · [LinkedIn](https://www.linkedin.com/in/your-profile) · [Live report](https://app.powerbi.com/your-report-link)
