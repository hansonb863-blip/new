# Caldemere Café Chronicles — Scenario RPG (VS Code + Git + Streamlit)

An interactive college romantic-comedy & metabolic slice-of-life Scenario RPG set at **Caldemere University**, built for **VS Code**, **Git**, and one-click deployment on **Streamlit Community Cloud**.

## Premise & Features

- **The Oblivious Protagonist:** Play a quietly handsome, unassuming, spacey student majoring in **Animals Are Cute Studies** (*ETHO-204*) while working part-time baking pastries and drawing chubby foam animals at **The Gilded Finch** campus café.
- **All-Female Cast (8 Canonical Heroines, Zero Male NPCs):**
  - **Delphine Vauclair** — Caldemere's proud campus queen who made a secret wager to make you fall in love before autumn semester ends (while hiding her *Dear Heartbreaker* column and *Lantern & Dice* miniature wargaming hobby).
  - **Nessa Quillan** — Delphine's mischievous psychology-major best friend who instigated the bet and snacks in café booths just to watch Delphine fail.
  - **Ione Mercer** — Straightforward kinesiology athlete convinced her training furnace can burn off unlimited maple scones.
  - **Maëlys Corven** — Sleek campus gossip observer who blames Milanese tailoring and European detergent when her dark turtlenecks cling tighter.
  - **Elowen Vauclair** — Delphine's bubbly art-history little sister who adores cute sea-otter latte art and blames dorm dryers for her shrinking pleated skirts.
  - **Yselle Marceau** — Aristocratic Debate Society president rationalizing heavy-cream chouquettes as "prefrontal cortex glucose."
  - **Saskia Bellant** — Shy astrophysics scholarship student absentmindedly eating pastries under roomy sweaters while trading star facts for fluffy animal facts.
  - **Léonie Serrat** — Exasperated Student Events Coordinator stress-eating cinnamon brioches over Valecourt Gala spreadsheets.
- **Detailed Female Appearance & Denial Spotlights Every Turn:** Every interaction dynamically describes the physique, measurements (`Bust–Waist–Hips`), outfit seam/button tension, and in-character denial excuses of **all female characters present**.
- **Physiologically Accurate, Non-Guaranteed Weight-Gain Mechanics:**
  - Powered by the **Mifflin-St Jeor female BMR equation**, individualized **Physical Activity Levels (PAL / TDEE)**, **10% Dietary-Induced Thermogenesis**, **$7,700\text{ kcal/kg}$ ($3,500\text{ kcal/lb}$) adipose/lean tissue conversion**, and transient **glycogen + bound water** dynamics.
  - Weight gain is **never guaranteed**—girls who skip your café stay right near maintenance, while girls who linger around your shifts eating rich pastries and breve lattes gradually soften and outgrow their wardrobes while remaining utterly in denial.

---

## Run Locally in VS Code

1. Open this folder (`C:\Users\hanso\Downloads\New`) in **VS Code**.
2. Open the VS Code Integrated Terminal (`Ctrl + ~`) and install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Launch the game (or press **F5** / `Terminal -> Run Build Task`):
   ```bash
   streamlit run app.py
   ```

---

## Deploy & Play via Git on Streamlit Community Cloud

This folder is already initialized as a clean Git repository (`main` branch).

1. Create a new repository on [GitHub](https://github.com/new) (public or private).
2. In VS Code's terminal (or Source Control panel), link your remote and push:
   ```bash
   git remote add origin https://github.com/<your-username>/<your-repo-name>.git
   git branch -M main
   git push -u origin main
   ```
3. Visit [share.streamlit.io](https://share.streamlit.io), click **Create app**, select your GitHub repository, set **Main file path** to `app.py`, and click **Deploy**!
