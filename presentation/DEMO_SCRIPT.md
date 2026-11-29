# CareFlow Intelligence — Single Decision-Scenario Demo Script

**Team:** Team 324 — 10Alytics Global Hackathon 2026 (Track 1)  
**Decision Scenario:** *How a UK Regional Health Authority Uses CareFlow Intelligence to Diagnose Post-Pandemic Elective Wait & Emergency Bottlenecks, Benchmark Against EU-10 Peers, and Explore Bounded Workforce & Capacity Scenarios.*

> **Organiser Submission Checks:**
> 1. **Demo Duration:** Confirm the official organiser time cap before recording (the PRD notes **2 minutes**; a **3-minute** extended version is also provided below).
> 2. **10 MB Video Size Limit:** The final recorded demo video **must be <= 10 MB**. See the exact FFmpeg compression command at the bottom of this script.

---

## Pre-Recording Setup (15 Seconds)
1. Launch cleanly from `CareFlow-Intelligence/`:
   ```powershell
   python -m streamlit run application/app.py --server.port 8501
   ```
2. Open `http://localhost:8501` at `1366×768` or `1280×720` (720p records crisp text while staying well under 10 MB!).
3. Confirm default state: **Executive Command**, `All 32 Dataset Countries`, `2018 Q1 – 2024 Q4`, `Population-Weighted Regional Average = ON`.

---

## Core 2-Minute Decision-Scenario Walkthrough (Recommended for 2-Min Limit)

### 0:00 – 0:25 | STEP 1 — PROBLEM IDENTIFICATION (`Executive Command`)
- **On Screen:** Clean light clinical header (`2018 Q1–2024 Q4`, synthetic dataset notice, SDG 3 & 12 scope), 6 KPI cards, 4 Dynamic Insights, and **32-Country Map**.
- **Narration:** *"Welcome—we are Team 324 presenting CareFlow Intelligence. Health authorities struggle to see why hospital congestion persists long after acute COVID waves fade. Starting on Executive Command, our audited 32-country dataset through 2024 Q4 immediately flags the macro shock: 32-country ICU occupancy jumped 9.5 percentage points during the acute pandemic, yet emergency 4-hour compliance hit its worst trough later—64.6% unweighted in 2022 Q3—and still hasn't fully recovered."*

### 0:25 – 0:55 | STEP 2 — EVIDENCE & PEER COMPARISON (`UK & Global Benchmarking`)
- **Action:** Click **UK & Global Benchmarking** in the left sidebar → set Peer Cohort to **EU Members (10)** → keep Spotlight Indicator on **Regional Median Elective Wait (Weeks)**.
- **On Screen:** Comparison strip (`United Kingdom` vs. `EU Members (10)` + Independent Spend/Capita), **5-Pillar Relative Comparison Radar** (spending excluded), and the UK vs. EU-10 trajectory.
- **Narration:** *"Now let's investigate a concrete decision scenario: the United Kingdom versus its EU-10 peers. Notice our 5-pillar radar intentionally excludes healthcare spending so higher expenditure never inflates a resilience score—spending is shown separately. Look at the trajectory: while EU-10 peers cut average regional median elective waits by 7.7 weeks—from 19.2 weeks in 2021 down to 11.5 weeks in 2024—UK waits doubled from 7.8 weeks in 2019 to 15.5 weeks in 2024. And we can expand the weighted-versus-unweighted table right here to keep aggregation completely transparent."*

### 0:55 – 1:25 | STEP 3 — ROOT-CAUSE OPERATIONAL & WORKFORCE EVIDENCE (`Hospital Operations` → `Workforce & Burnout`)
- **Action:** Click **Hospital Operations & Strain** briefly to show the Project-Defined Strain Index & UK's 12 simulated regions, then click **Workforce & Burnout**.
- **On Screen:** Annual Q4 frequency notice, Vacancy vs. Burnout scatter (`r = +0.580`), and 2024 Q4 UK vs. EU-10 vacancy comparison.
- **Narration:** *"Why did UK recovery stall? Hospital Operations lets planners inspect compounding ICU, ED, length-of-stay, and avoidable 30-day readmission proxies—our SDG 12 operational resource-efficiency lens—without claiming unmeasured physical waste. Switching to Workforce & Burnout, annual Q4 staff surveys reveal UK clinical vacancies at 13.6% unweighted in 2024—nearly double the EU-10's 7.2%—alongside a strong +0.580 observational association between vacancies and staff burnout."*

### 1:25 – 2:00 | STEP 4 & 5 — BOUNDED SCENARIO EXPLORATION & OPERATIONAL IMPLICATION (`What-If Simulator & Data`)
- **Action:** Click **What-If Simulator & Data** (Target: `United Kingdom`, 2024 Q4 baseline). Adjust **Clinical Vacancy Rate** to `-4.0 pp` and **Staff Burnout Index** to `-8.0 pts` while keeping beds modest (`+0.5/1k`). Point to the validation table (`Ridge α = 1.5`, `GroupKFold R²`, `Chronological R²`, `Training R²`) and the **Curated vs. Full CSV Export**.
- **Narration:** *"Finally, planners test bounded workforce and capacity levers against the UK's 2024 Q4 baseline. Unlike black-box demos, CareFlow enforces physical bounds so impossible negative beds or >100% vacancies can't occur, warns if inputs extrapolate beyond training data, and displays 5-fold GroupKFold by `system_id` alongside chronological validation—honestly preserving negative R² where linear levers don't generalise. The takeaway for UK planners: prioritising workforce retention alongside targeted bed capacity shows the strongest observational alignment with emergency throughput recovery—and in Phase 3, our star schema is ready to ingest facility-level medicine inventory, expiry, and waste feeds. Thank you!"*

---

## Optional 3-Minute Extension (If Organiser Allows 3 Minutes)
- **+20s on Disease Burden & Spend:** Briefly click **Disease Burden & Spend** to highlight how CareFlow separates age-adjusted diabetes (`20–79`) from crude all-age CVD/cancer rates and displays UK vs. EU-10 2024 spending (`$5,307` vs. `$6,126` unweighted / `$5,276` vs. `$5,563` pop-weighted) independently of efficiency.
- **+20s on Sidebar Controls & Reset Filters:** Open the compact `Geography` expander in the sidebar to demonstrate selected-item counts, toggle **Population-Weighted Regional Average**, and click **Reset Filters**.
- **+20s on Extrapolation Safety:** Drag a slider to an extreme edge on a low-resource country (e.g., Ethiopia) to show the live extrapolation warning banner firing cleanly.

---

## Organiser <= 10 MB Video Compliance Checklist

To keep a crisp 2-minute `1280×720` screen recording well under the **10 MB** upload cap:
1. Record at `1280×720`, `24` or `30` fps (clean UI slides compress extremely well with H.264!).
2. Compress with FFmpeg (targets ~500 kbps video + 64 kbps mono audio ≈ **7.8 MB** for a 2:00 video):
   ```powershell
   ffmpeg -i raw_demo.mp4 -vf "scale=1280:720" -r 24 -c:v libx264 -preset slow -b:v 500k -maxrate 650k -bufsize 1000k -pix_fmt yuv420p -c:a aac -ac 1 -b:a 64k -movflags +faststart careflow_team324_demo.mp4
   ```
3. Verify file size before uploading:
   ```powershell
   (Get-Item careflow_team324_demo.mp4).Length / 1MB
   ```
   Confirm the result is **strictly `< 10.0 MB`** and play back the compressed file to verify text and charts remain crisp.
