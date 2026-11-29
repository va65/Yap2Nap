import csv
import os

# File name for persistent data storage
DATA_FILE = "yap2nap_logs.csv"


def calculate_battery_score(sleep, alone, social, study):
    """Module 2: Social Battery Calculator

    Calculates the Social Battery Score (0-100%) based on daily inputs.
    Formula: (Sleep * 8 + Alone * 6) - (Social * 7 + Study * 4) + 20
    """
    raw_score = (sleep * 8 + alone * 6) - (social * 7 + study * 4) + 20
    # Bound score strictly between 0% and 100%
    score = max(0.0, min(100.0, raw_score))
    return score


def analyze_yap_nap_ratio(social, sleep):
    """Module 3: Yap2Nap Analyzer

    Calculates and categorizes the ratio of social time ("Yap") to sleep ("Nap").
    """
    if sleep == 0:
        return "N/A (No sleep logged)", "Extreme strain risk due to zero sleep!"

    ratio = social / sleep

    if ratio > 1.5:
        category = "High Strain"
        interpretation = "Flags heavy social strain and burnout risk."
    elif 0.5 <= ratio <= 1.5:
        category = "Balanced"
        interpretation = "Indicates healthy energy management."
    else:
        category = "Low Socialization"
        interpretation = "Indicates high rest or potential isolation."

    return f"{ratio:.2f} ({category})", interpretation


def get_personalized_insights(score, sleep, social, study, alone):
    """Module 5: Personalized Insights

    Identifies drainers/boosters and gives tailored suggestions.
    """
    insights = []

    # Score-based recommendations
    if score < 30:
        insights.append(
            "⚠️ Battery Low: Advising immediate uninterrupted downtime."
        )
    elif score >= 70:
        insights.append(
            "⚡ Battery High: Great time for social events or group studies!"
        )
    else:
        insights.append(
            "👍 Battery Moderate: Keep balancing your rest and activities."
        )

    # Sleep-deprivation check
    if sleep < 6:
        insights.append("😴 Sleep Alert: Triggers a sleep-deprivation alert.")

    # Drainer vs Booster analysis
    drainers = []
    boosters = []

    if social > 4:
        drainers.append(f"High Social Interaction ({social} hrs)")
    if study > 5:
        drainers.append(f"Heavy Study Load ({study} hrs)")
    if sleep >= 7:
        boosters.append(f"Good Sleep ({sleep} hrs)")
    if alone >= 2:
        boosters.append(f"Sufficient Alone Time ({alone} hrs)")

    return insights, drainers, boosters


def log_daily_activity():
    """Module 1: Daily Activity Logger

    Collects inputs with validation, calculates metrics, and saves to file.
    """
    print("\n--- 📝 Daily Activity Logger ---")
    day = input("Enter Day/Date (e.g., Monday or 2026-10-05): ").strip()
    if not day:
        day = "Day 1"

    # Input validation using try-except to handle non-numeric values gracefully
    try:
        sleep = float(input("Enter Sleep hours (e.g., 7.5): "))
        alone = float(input("Enter Alone/Solitary hours (e.g., 2.0): "))
        social = float(input("Enter Social Interaction hours (e.g., 3.0): "))
        study = float(input("Enter Study hours (e.g., 4.0): "))

        if any(h < 0 for h in [sleep, alone, social, study]):
            print(
                "❌ Error: Hours cannot be negative values. Please try again."
            )
            return
    except ValueError:
        print(
            "❌ Invalid input! Please enter valid numeric numbers for hours."
        )
        return

    # Calculations
    score = calculate_battery_score(sleep, alone, social, study)
    ratio_str, interpretation = analyze_yap_nap_ratio(social, sleep)
    insights, drainers, boosters = get_personalized_insights(
        score, sleep, social, study, alone
    )

    # Display real-time output
    print("\n" + "=" * 50)
    print(f"📊 SUMMARY REPORT FOR {day.upper()}")
    print("=" * 50)
    print(f"🔋 Social Battery Score : {score:.1f}%")
    print(f"🗣️ Yap/Nap Ratio        : {ratio_str}")
    print(f"💡 Yap/Nap Analysis     : {interpretation}")
    print(
        f"🔴 Major Drainers        : {', '.join(drainers) if drainers else 'None'}"
    )
    print(
        f"🟢 Major Boosters        : {', '.join(boosters) if boosters else 'None'}"
    )
    print("\n📌 Personalized Recommendations:")
    for insight in insights:
        print(f"  • {insight}")
    print("=" * 50)

    # Save data to CSV file for persistent storage
    file_exists = os.path.exists(DATA_FILE)
    try:
        with open(DATA_FILE, mode="a", newline="") as file:
            writer = csv.writer(file)
            # Write header if file is newly created
            if not file_exists:
                writer.writerow(
                    ["Day", "Sleep", "Alone", "Social", "Study", "BatteryScore"]
                )
            writer.writerow([day, sleep, alone, social, study, f"{score:.1f}"])
        print("✅ Entry saved successfully to 'yap2nap_logs.csv'!\n")
    except IOError:
        print("❌ Error: Could not save data to the file.")


def analyze_weekly_patterns():
    """Module 4: Weekly Pattern Analyzer

    Reads persistent file records to evaluate trends across logged days.
    """
    print("\n--- 📈 Weekly Pattern & Trend Analyzer ---")
    if not os.path.exists(DATA_FILE):
        print(
            "⚠️ No log file found yet. Please log a daily activity first (Option 1)."
        )
        return

    try:
        with open(DATA_FILE, mode="r") as file:
            reader = list(csv.reader(file))
            if len(reader) <= 1:
                print(
                    "⚠️ No entries recorded yet in the CSV file. Add more logs to see trends."
                )
                return

            header = reader[0]
            data_rows = reader[1:]

            print(
                f"\n{data_rows[-1][0]:<12} | {header[1]:<6} | {header[2]:<6} | {header[3]:<6} | {header[4]:<6} | {header[5]:<12}"
            )
            print("-" * 68)

            scores = []
            for row in data_rows:
                if len(row) == 6:
                    day, sleep, alone, social, study, score = row
                    scores.append(float(score))
                    print(
                        f"{day:<12} | {sleep:<6} | {alone:<6} | {social:<6} | {study:<6} | {score}%"
                    )

            if scores:
                avg_score = sum(scores) / len(scores)
                print("-" * 68)
                print(f"📊 Average Battery Score Across Logs: {avg_score:.1f}%")
                print(f"🗓️ Total Days Tracked               : {len(scores)}")
    except IOError:
        print("❌ Error: Could not read the log file.")


def main():
    """Main interactive menu system using a while loop."""
    while True:
        print("\n=====================================")
        print("      🔋 YAP 2 NAP SYSTEM 🌙       ")
        print("=====================================")
        print("1. Log Daily Activity (Module 1)")
        print("2. View Weekly Patterns & History (Module 4)")
        print("3. Exit Program")

        choice = input("Select an option (1-3): ").strip()

        if choice == "1":
            log_daily_activity()
        elif choice == "2":
            analyze_weekly_patterns()
        elif choice == "3":
            print(
                "\nThank you for using Yap 2 Nap! Keep balancing your energy! 👋"
            )
            break
        else:
            print("❌ Invalid choice. Please enter 1, 2, or 3.")


def check_24h_balance(sleep, alone, social, study):
    """#1: Checks total logged hours against a 24-hour day."""
    total_hours = round(sleep + alone + social + study, 1)

    if total_hours > 24.0:
        over_by = round(total_hours - 24.0, 1)
        return (
            f"⚠️ Over 24h Alert: {total_hours} hrs logged ({over_by} hrs over 24h)."
        )
    elif total_hours == 24.0:
        return "⏱️ Full 24 Hours Accounted For: Every hour of your day is mapped."
    else:
        remaining = round(24.0 - total_hours, 1)
        return f"🕒 24h Balance: {total_hours} hrs logged, {remaining} hrs untracked/free."


def analyze_burnout_and_streaks(records):
    """#4: Tracks balanced streaks (40%-70%) and consecutive high-strain days."""
    current_streak = 0
    best_streak = 0
    consecutive_strain_days = 0
    burnout_flagged = False

    for r in records:
        score = r["BatteryScore"]
        sleep = r["Sleep"]
        social = r["Social"]

        # Balanced energy streak check
        if 40.0 <= score <= 70.0:
            current_streak += 1
            if current_streak > best_streak:
                best_streak = current_streak
        else:
            current_streak = 0

        # Consecutive burnout / high-strain check
        high_ratio = (sleep == 0 and social > 0) or (
            sleep > 0 and (social / sleep) > 1.5
        )
        is_strained = high_ratio or (score < 30.0)

        if is_strained:
            consecutive_strain_days += 1
            if consecutive_strain_days >= 2:
                burnout_flagged = True
        else:
            consecutive_strain_days = 0

    return {
        "current_streak": current_streak,
        "best_streak": best_streak,
        "consecutive_strain_days": consecutive_strain_days,
        "burnout_flagged": burnout_flagged,
    }
main()