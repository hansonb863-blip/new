# Caldemere Café Chronicles — Scenario RPG (Claude Sonnet 5.6 + Streamlit)

An interactive college romantic-comedy & slice-of-life Scenario RPG set at **Caldemere University**, starring **Leo** (a quietly handsome, airheaded *Animals Are Cute Studies* major and barista at **The Gilded Finch**) and powered by **Anthropic Claude Sonnet 5.6** (`claude-sonnet-5-6`).

## Key Physiological & Narrative Mechanics

- **Multi-Week to Monthly Time Skips (7–60 Days):** Dedicated sidebar simulator (`1 Week`, `Couple Weeks / 14 Days`, `3 Weeks`, `1 Full Month / 30 Days`, or custom slider) *plus* natural-language detection when typing actions like `"A couple weeks pass through Thanksgiving..."` or `"Skip ahead a month"`.
- **Individualized Metabolism & Consumption Rates:** Every student has her own resting metabolic factor (`0.92x–1.08x`), lean-mass-aware Mifflin-St Jeor + Katch-McArdle BMR, NEAT fidgeting adaptation (`5%–13%`), consumption rate (`0.94x–1.36x`), and satiety displacement (`15%–25%`).
- **Thanksgiving Feast Calories:** Models Caldemere's 4-day **Week 11 Thanksgiving Break & Harvest Banquet** (or toggleable holiday feast weekends during any time skip) with individualized Thanksgiving banquet & pie calories (`3,650–5,250+ kcal/day` scaled by an adjustable feast richness slider).
- **Two-Compartment Body Fat Percentage (`BF%`) Tracking:** Uses Forbes / Hall NIH dynamic partitioning ($9,400\text{ kcal/kg}$ Adipose Fat vs. $1,800\text{ kcal/kg}$ Lean Mass) to track live **Body Fat %**, **Fat Mass**, and **Lean Mass** across spotlight cards, dossiers, time-skip reports, and interactive Altair trajectory charts.

## Run Locally or Deploy via Git on Streamlit Cloud

1. Extract into your project folder (e.g. `C:\Users\hanso\Downloads\New`) and run:
   ```powershell
   pip install -r requirements.txt
   streamlit run app.py
   ```
2. Push to GitHub (`git add . && git commit -m "Add multi-week time skips, Body Fat %, metabolism/consumption & Thanksgiving mechanics" && git push`) so Streamlit Community Cloud reloads automatically.
