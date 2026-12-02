import csv
import os

DATA_FILE = "yap2nap_logs.csv"


class Yap2NapBackend:
    # F2: Calculate Social Battery Score (0% to 100%)
    def calculate_battery_score(self, sleep, alone, social, study):
        raw_score = (sleep * 8 + alone * 6) - (social * 7 + study * 4) + 20
        if raw_score > 100.0:
            return 100.0
        elif raw_score < 0.0:
            return 0.0
        else:
            return raw_score

    # F2: Calculate Social ('Yap') to Sleep ('Nap') ratio
    def analyze_yap_nap_ratio(self, social, sleep):
        if sleep == 0:
            return "N/A", "Extreme burnout risk (Zero sleep logged!)"

        ratio = social / sleep
        if ratio > 1.5:
            return f"{ratio:.2f} (High Strain)", "Heavy social strain and burnout risk."
        elif ratio >= 0.5:
            return f"{ratio:.2f} (Balanced)", "Healthy energy management."
        else:
            return f"{ratio:.2f} (Low Social)", "High rest or potential isolation."

    # F1: Check total logged hours against a 24-hour day
    def check_24h_balance(self, sleep, alone, social, study):
        total = round(sleep + alone + social + study, 1)
        if total > 24.0:
            over = round(total - 24.0, 1)
            return f"⚠️ Over 24h Alert: Logged {total} hrs ({over} hrs over 24h)."
        elif total == 24.0:
            return "⏱️ Full 24 Hours Accounted For: Every hour of your day is mapped."
        else:
            left = round(24.0 - total, 1)
            return f"🕒 24h Balance: {total} hrs logged, {left} hrs untracked/free."

    # F3: Generate rule-based recommendations, drainers, and boosters
    def generate_recommendations(self, score, sleep, social, study, alone):
        insights = []
        drainers = []
        boosters = []

        if score < 30:
            insights.append("Battery Low: Advising immediate uninterrupted downtime.")
        elif score >= 70:
            insights.append("Battery High: Great time for social events or group study!")
        else:
            insights.append("Battery Moderate: Maintain your balanced routine.")

        if sleep < 6:
            insights.append("Sleep Alert: Sleep deprivation detected (< 6 hrs).")

        if social > 4:
            drainers.append(f"High Socializing ({social} hrs)")
        if study > 5:
            drainers.append(f"Heavy Workload ({study} hrs)")
        if sleep >= 7:
            boosters.append(f"Good Rest ({sleep} hrs)")
        if alone >= 2:
            boosters.append(f"Solitude Time ({alone} hrs)")

        return insights, drainers, boosters

    # F1: Save a daily record into the CSV file
    def save_log(self, day, sleep, alone, social, study, score):
        file_exists = os.path.exists(DATA_FILE) and os.path.getsize(DATA_FILE) > 0
        with open(DATA_FILE, mode="a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(["Day", "Sleep", "Alone", "Social", "Study", "BatteryScore"])
            writer.writerow([day, sleep, alone, social, study, f"{score:.1f}"])

    # F1/F4: Read all saved records from the CSV file
    def get_all_logs(self):
        if not os.path.exists(DATA_FILE) or os.path.getsize(DATA_FILE) == 0:
            return []

        records = []
        with open(DATA_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                records.append({
                    "Day": row["Day"],
                    "Sleep": float(row["Sleep"]),
                    "Alone": float(row["Alone"]),
                    "Social": float(row["Social"]),
                    "Study": float(row["Study"]),
                    "BatteryScore": float(row["BatteryScore"]),
                })
        return records

    # F4: Track balanced streaks (40-70%) and consecutive burnout days
    def analyze_burnout_and_streaks(self, records):
        current_streak = 0
        best_streak = 0
        strain_days = 0
        burnout_flagged = False

        for r in records:
            if 40.0 <= r["BatteryScore"] <= 70.0:
                current_streak += 1
                if current_streak > best_streak:
                    best_streak = current_streak
            else:
                current_streak = 0

            high_ratio = (r["Sleep"] == 0 and r["Social"] > 0) or (
                r["Sleep"] > 0 and (r["Social"] / r["Sleep"]) > 1.5
            )
            if high_ratio or r["BatteryScore"] < 30.0:
                strain_days += 1
                if strain_days >= 2:
                    burnout_flagged = True
            else:
                strain_days = 0

        return current_streak, best_streak, strain_days, burnout_flagged

    # F4: Compare average battery scores for high vs. low habits
    def get_habit_average(self, records, habit_name, threshold, above_or_equal=False):
        high_scores = []
        low_scores = []

        for r in records:
            value = r[habit_name]
            score = r["BatteryScore"]

            if above_or_equal:
                is_high = value >= threshold
            else:
                is_high = value > threshold

            if is_high:
                high_scores.append(score)
            else:
                low_scores.append(score)

        high_avg = round(sum(high_scores) / len(high_scores), 1) if high_scores else None
        low_avg = round(sum(low_scores) / len(low_scores), 1) if low_scores else None
        return high_avg, low_avg

    # F5: Simulate tomorrow's schedule without saving to CSV
    def simulate_recharge_plan(self, sleep, alone, social, study):
        score = self.calculate_battery_score(sleep, alone, social, study)
        ratio_str, status = self.analyze_yap_nap_ratio(social, sleep)
        balance_msg = self.check_24h_balance(sleep, alone, social, study)

        if score < 70.0:
            extra_sleep = round((70.0 - score) / 8.0, 1)
        else:
            extra_sleep = 0.0

        return score, ratio_str, status, balance_msg, extra_sleep


class Yap2NapFrontend:
    def __init__(self):
        self.backend = Yap2NapBackend()

    # Helper method to get and validate 4 numeric inputs
    def get_valid_hours(self):
        sleep = float(input("Enter Sleep hours: "))
        alone = float(input("Enter Alone/Solitary hours: "))
        social = float(input("Enter Social Interaction hours: "))
        study = float(input("Enter Study hours: "))

        if sleep < 0 or alone < 0 or social < 0 or study < 0:
            raise ValueError("Hours cannot be negative.")

        return sleep, alone, social, study

    # Option 1 UI: Daily Activity Logger
    def render_logger_ui(self):
        print("\n--- 📝 Daily Activity Logger ---")
        day = input("Enter Day/Date (e.g., Monday): ").strip()
        if day == "":
            day = "Day 1"

        try:
            sleep, alone, social, study = self.get_valid_hours()
        except ValueError as err:
            print(f"❌ Invalid input: {err}")
            return

        score = self.backend.calculate_battery_score(sleep, alone, social, study)
        ratio_str, status = self.backend.analyze_yap_nap_ratio(social, sleep)
        balance_msg = self.backend.check_24h_balance(sleep, alone, social, study)
        insights, drainers, boosters = self.backend.generate_recommendations(
            score, sleep, social, study, alone
        )

        print("\n" + "=" * 50)
        print(f"📊 SUMMARY REPORT FOR {day.upper()}")
        print("=" * 50)
        print(f"🔋 Social Battery Score : {score:.1f}%")
        print(f"🗣️ Yap/Nap Ratio        : {ratio_str}")
        print(f"💡 Status Analysis      : {status}")
        print(f"⏱️ Day Budget Check     : {balance_msg}")
        print(f"🔴 Major Drainers       : {', '.join(drainers) if drainers else 'None'}")
        print(f"🟢 Major Boosters       : {', '.join(boosters) if boosters else 'None'}")
        print("\n📌 Recommendations:")
        for item in insights:
            print(f"  • {item}")
        print("=" * 50)

        try:
            self.backend.save_log(day, sleep, alone, social, study, score)
            print("✔ Saved to backend CSV storage!")
        except IOError:
            print("❌ Error: Could not save data to the file (close CSV if open in Excel).")

    # Option 2 UI: Weekly Analytics, Streaks & Correlations
    def render_weekly_analytics_ui(self):
        print("\n--- 📈 Weekly Analytics, Streaks & Correlations ---")
        records = self.backend.get_all_logs()

        if len(records) == 0:
            print("⚠️ No entries found yet. Please log a daily activity first (Option 1).")
            return

        print("\nRecorded Log History:")
        print(f"{'Day':<12} | {'Sleep':<6} | {'Alone':<6} | {'Social':<6} | {'Study':<6} | {'Battery'}")
        print("-" * 60)

        total_score = 0
        peak_day = records[0]
        low_day = records[0]

        for r in records:
            print(
                f"{r['Day']:<12} | {r['Sleep']:<6.1f} | {r['Alone']:<6.1f} | "
                f"{r['Social']:<6.1f} | {r['Study']:<6.1f} | {r['BatteryScore']:.1f}%"
            )
            total_score += r["BatteryScore"]
            if r["BatteryScore"] > peak_day["BatteryScore"]:
                peak_day = r
            if r["BatteryScore"] < low_day["BatteryScore"]:
                low_day = r

        print("-" * 60)
        avg_score = total_score / len(records)
        print(f"📊 Average Battery Score: {avg_score:.1f}%")
        print(f"🏆 Peak Energy Day      : {peak_day['Day']} ({peak_day['BatteryScore']:.1f}%)")
        print(f"🪫 Lowest Battery Day   : {low_day['Day']} ({low_day['BatteryScore']:.1f}%)")

        # Streaks & Burnout
        cur_streak, best_streak, strain_days, burnout = self.backend.analyze_burnout_and_streaks(records)
        print("\n🔥 STREAK & BURNOUT TRACKER:")
        print(f"  • Current Balanced Streak (40%-70%): {cur_streak} day(s)")
        print(f"  • Best Balanced Streak             : {best_streak} day(s)")
        if burnout:
            print(f"  • Burnout Status: ⚠️ ALERT! {strain_days} consecutive high-strain days detected.")
        else:
            print("  • Burnout Status: ✅ No consecutive burnout pattern detected.")

        # ASCII Bar Chart
        print("\n📉 BATTERY TREND CHART (0% - 100%):")
        for r in records:
            bar = "█" * int(r["BatteryScore"] // 5)
            print(f"{r['Day']:<12} | {bar:<20} {r['BatteryScore']:.1f}%")

        # Personal Habit Correlations
        print("\n🧠 PERSONAL HABIT CORRELATION (DRAINERS VS. BOOSTERS):")
        habits = [
            ("Social (>4h vs <=4h)", "Social", 4, False),
            ("Study (>5h vs <=5h)", "Study", 5, False),
            ("Sleep (>=7h vs <7h)", "Sleep", 7, True),
        ]
        for label, key, limit, is_gte in habits:
            high_avg, low_avg = self.backend.get_habit_average(records, key, limit, is_gte)
            if high_avg is not None and low_avg is not None:
                diff = round(high_avg - low_avg, 1)
                tag = "Boost" if diff >= 0 else "Drain"
                sign = "+" if diff >= 0 else ""
                print(f"  • {label:<22}: Avg {high_avg}% vs {low_avg}% ({sign}{diff}% {tag})")
            else:
                print(f"  • {label:<22}: Avg {high_avg or 'N/A'}% vs {low_avg or 'N/A'}% (Need more logs)")

    # Option 3 UI: 'What-If' Recharge Plan Simulator
    def render_simulator_ui(self):
        print("\n--- 🧪 'What-If' Recharge Plan Simulator ---")
        try:
            sleep, alone, social, study = self.get_valid_hours()
        except ValueError as err:
            print(f"❌ Invalid input: {err}")
            return

        score, ratio_str, status, balance_msg, extra_sleep = self.backend.simulate_recharge_plan(
            sleep, alone, social, study
        )

        print("\n" + "=" * 50)
        print("🔮 PROJECTED SIMULATION RESULTS")
        print("=" * 50)
        print(f"🔋 Projected Battery Score : {score:.1f}%")
        print(f"🗣️ Projected Yap/Nap Ratio : {ratio_str}")
        print(f"💡 Status Forecast         : {status}")
        print(f"⏱️ Day Budget Check        : {balance_msg}")
        if extra_sleep > 0:
            print(f"💤 Recharge Tip            : Add ~{extra_sleep} more hrs of sleep to hit 70% optimal battery!")
        else:
            print("✨ Recharge Tip            : Optimal energy target (>=70%) already achieved!")
        print("=" * 50)

    # Main interactive menu loop
    def start_app(self):
        while True:
            print("\n" + "=" * 40)
            print("      🔋 YAP 2 NAP SYSTEM (PRO) 🌙")
            print("=" * 40)
            print("1. Log Daily Activity")
            print("2. View Weekly Analytics, Streaks & Correlations")
            print("3. 'What-If' Recharge Plan Simulator")
            print("4. Exit Program")
            choice = input("Select an option (1-4): ").strip()

            if choice == "1":
                self.render_logger_ui()
            elif choice == "2":
                self.render_weekly_analytics_ui()
            elif choice == "3":
                self.render_simulator_ui()
            elif choice == "4":
                print("👋 Exiting Yap 2 Nap. Stay balanced!")
                break
            else:
                print("⚠️ Invalid choice. Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    app = Yap2NapFrontend()
    app.start_app()