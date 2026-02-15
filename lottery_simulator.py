"""
Lottery Simulator
Pick a real-world style lottery, get random numbers, run draws, and see prizes.
"""

import math
import random
from collections import Counter

def out(*args, **kwargs):
    """Print to console and flush so output appears immediately."""
    kwargs.setdefault("flush", True)
    print(*args, **kwargs)

# Real-world style lotteries: name, ticket $, number range, picks, prize $ per match count
LOTTERIES = [
    {
        "name": "Lotto 6/49 (Canada)",
        "ticket_price": 3,
        "min": 1,
        "max": 49,
        "picks": 6,
        "prizes": {3: 10, 4: 80, 5: 2_500, 6: 5_000_000},
    },
    {
        "name": "Lotto 6/52 (US style)",
        "ticket_price": 2,
        "min": 1,
        "max": 52,
        "picks": 6,
        "prizes": {3: 5, 4: 50, 5: 1_000, 6: 10_000_000},
    },
    {
        "name": "UK National Lottery (Lotto)",
        "ticket_price": 2,
        "min": 1,
        "max": 59,
        "picks": 6,
        "prizes": {3: 30, 4: 140, 5: 1_750, 6: 7_000_000},
    },
    {
        "name": "Powerball main numbers (5/69)",
        "ticket_price": 2,
        "min": 1,
        "max": 69,
        "picks": 5,
        "prizes": {3: 7, 4: 100, 5: 1_000_000},
    },
    {
        "name": "Mega Millions main numbers (5/70)",
        "ticket_price": 2,
        "min": 1,
        "max": 70,
        "picks": 5,
        "prizes": {3: 10, 4: 500, 5: 5_000_000},
    },
    {
        "name": "EuroMillions main numbers (5/50)",
        "ticket_price": 2.5,
        "min": 1,
        "max": 50,
        "picks": 5,
        "prizes": {3: 15, 4: 100, 5: 2_000_000},
    },
    {
        "name": "Super 7 (Canada) - 7 numbers",
        "ticket_price": 2,
        "min": 1,
        "max": 47,
        "picks": 7,
        "prizes": {4: 10, 5: 100, 6: 2_500, 7: 2_500_000},
    },
    {
        "name": "Pick 5 (5/39)",
        "ticket_price": 1,
        "min": 1,
        "max": 39,
        "picks": 5,
        "prizes": {3: 5, 4: 50, 5: 50_000},
    },
    {
        "name": "Pick 4 (4/24)",
        "ticket_price": 1,
        "min": 1,
        "max": 24,
        "picks": 4,
        "prizes": {2: 2, 3: 20, 4: 1_000},
    },
]


def draw_numbers(lottery):
    """Draw the required number of unique numbers for this lottery."""
    p = lottery["picks"]
    lo, hi = lottery["min"], lottery["max"]
    return sorted(random.sample(range(lo, hi + 1), p))


def get_random_numbers(lottery):
    """Pick random numbers (your ticket) for this lottery."""
    p = lottery["picks"]
    lo, hi = lottery["min"], lottery["max"]
    return sorted(random.sample(range(lo, hi + 1), p))


def count_matches(user, drawn):
    """Return how many numbers match."""
    return len(set(user) & set(drawn))


def prize_for_matches(lottery, match_count):
    """Return prize in dollars for this many matches (0 if no prize tier)."""
    return lottery["prizes"].get(match_count, 0)


def lottery_odds(lottery):
    """Return dict of match_count -> (probability, odds_as_1_in_X)."""
    n = lottery["max"] - lottery["min"] + 1
    k = lottery["picks"]
    if k > n:
        return {}
    total_ways = math.comb(n, k)
    result = {}
    for m in range(k + 1):
        if m > k or (k - m) > (n - k):
            continue
        # Ways to match m: choose m from your k, choose (k-m) from the (n-k) you didn't pick
        ways = math.comb(k, m) * math.comb(n - k, k - m)
        prob = ways / total_ways
        odds = (1 / prob) if prob > 0 else float("inf")
        result[m] = (prob, odds)
    return result


def expected_value(lottery):
    """Expected $ return per ticket (sum of prob(m)*prize(m))."""
    odds_dict = lottery_odds(lottery)
    ev = 0.0
    for m, (prob, _) in odds_dict.items():
        ev += prob * lottery["prizes"].get(m, 0)
    return ev


def choose_lottery():
    """Show menu and return the selected lottery dict."""
    out("\nChoose a lottery:")
    for i, lotto in enumerate(LOTTERIES, 1):
        picks = lotto["picks"]
        high = lotto["max"]
        out(f"  {i:2}. {lotto['name']} (pick {picks} from 1-{high})")
    out(f"  {len(LOTTERIES) + 1}. Random lottery")
    while True:
        try:
            raw = input("\nEnter number (1-{}): ".format(len(LOTTERIES) + 1)).strip()
            n = int(raw)
            if 1 <= n <= len(LOTTERIES):
                return LOTTERIES[n - 1]
            if n == len(LOTTERIES) + 1:
                return random.choice(LOTTERIES)
        except ValueError:
            pass
        out("Invalid. Enter a number from the menu.")


def main():
    while True:
        out("=" * 54)
        out("            LOTTERY SIMULATOR")
        out("=" * 54)

        lottery = choose_lottery()
        picks = lottery["picks"]
        high = lottery["max"]

        ticket_price = lottery.get("ticket_price", 2)
        out(f"\nSelected: {lottery['name']}  (${ticket_price:,.2f} per ticket)")
        tiers_str = ", ".join(f"{m}=${p:,}" for m, p in sorted(lottery["prizes"].items()))
        out(f"Prize tiers: {tiers_str}")

        # Odds and expected value
        odds_dict = lottery_odds(lottery)
        out("\nOdds (1 in X):")
        for m in range(picks + 1):
            if m in odds_dict:
                _, odds_1_in = odds_dict[m]
                if odds_1_in == float("inf"):
                    odds_str = "impossible"
                elif odds_1_in >= 1_000_000:
                    odds_str = f"{odds_1_in:,.0f}"
                else:
                    odds_str = f"{odds_1_in:,.0f}"
                prize = lottery["prizes"].get(m, 0)
                prize_str = f"  ->  ${prize:,}" if prize else ""
                out(f"  {m} matches: 1 in {odds_str}{prize_str}")
        ev = expected_value(lottery)
        ev_per_dollar = (ev / ticket_price * 100) if ticket_price > 0 else 0
        out(f"\nExpected value per ${ticket_price:,.2f} ticket: ${ev:,.2f}  ({ev_per_dollar:.1f} cents per $1 spent)")

        # Same numbers vs new each draw
        out("\nUse same numbers every draw (s) or new random numbers each draw (n)? [s]: ", end="")
        same_numbers = True
        raw_mode = input().strip().lower()
        if raw_mode == "n":
            same_numbers = False
            out("Mode: new random ticket each draw.")
        else:
            out("Mode: same ticket every draw.")

        user = get_random_numbers(lottery)
        if same_numbers:
            out(f"\nYour numbers (random): {user}")
        else:
            out("\n(New random numbers will be generated for each draw.)")

        out("\nHow many draws to simulate? (e.g. 10, 100, 1,000): ", end="")
        try:
            n_draws = max(1, min(1_000_000, int(input().strip())))
        except ValueError:
            n_draws = 100

        out(f"\nRunning {n_draws:,} draw(s)...\n")
        matches_count = Counter()
        winnings_by_tier = Counter()  # match_count -> total $ won
        total_won = 0
        winning_draws_count = 0
        max_single_win = 0
        number_freq = Counter()  # how often each number was drawn (for hot/cold)

        for i in range(n_draws):
            if not same_numbers:
                user = get_random_numbers(lottery)
            drawn = draw_numbers(lottery)
            for num in drawn:
                number_freq[num] += 1
            m = count_matches(user, drawn)
            matches_count[m] += 1
            prize = prize_for_matches(lottery, m)
            if prize > 0:
                winnings_by_tier[m] += prize
                total_won += prize
                winning_draws_count += 1
                max_single_win = max(max_single_win, prize)
            if n_draws <= 10:
                prize_str = f" ${prize:,}" if prize else ""
                out(f"  Draw {i + 1}: {drawn}  ->  {m} match(es){prize_str}")

        out("\n" + "-" * 54)
        out("RESULTS")
        out("-" * 54)
        for m in range(picks + 1):
            count = matches_count.get(m, 0)
            pct = 100 * count / n_draws if n_draws else 0
            prize = prize_for_matches(lottery, m)
            tier_won = winnings_by_tier.get(m, 0)
            prize_label = f"${prize:,}" if prize else "-"
            won_label = f"  ->  ${tier_won:,.0f} won" if tier_won else ""
            out(f"  {m} matches: {count:>10,} times  ({pct:5.2f}%)  prize {prize_label}{won_label}")
        out("-" * 54)
        out(f"  TOTAL WON: ${total_won:,.2f}")
        out("-" * 54)

        # Spending and statistics
        total_spent = ticket_price * n_draws
        net_earnings = total_won - total_spent
        roi_pct = (net_earnings / total_spent * 100) if total_spent > 0 else 0

        out("")
        out("SPENDING & STATISTICS")
        out("-" * 54)
        out(f"  Tickets played:     {n_draws:,}")
        out(f"  Total spent:        ${total_spent:,.2f}")
        out(f"  Total won:          ${total_won:,.2f}")
        out(f"  Net earnings:       ${net_earnings:+,.2f}  {'(profit)' if net_earnings >= 0 else '(loss)'}")
        out(f"  Return on investment: {roi_pct:+.1f}%") 
        out(f"  Winning draws:      {winning_draws_count:,} of {n_draws:,}  ({100 * winning_draws_count / n_draws:.1f}%)")
        out(f"  Biggest single win: ${max_single_win:,.2f}")
        out("-" * 54)

        # Hot/cold numbers (from drawn numbers across all draws)
        if number_freq:
            hottest = number_freq.most_common(10)
            coldest = sorted(number_freq.items(), key=lambda x: (x[1], x[0]))[:10]
            out("")
            out("NUMBER FREQUENCY (in winning draws)")
            out("-" * 54)
            out("  Hottest (drawn most):  " + ", ".join(f"{n} ({c:,})" for n, c in hottest))
            out("  Coldest (drawn least): " + ", ".join(f"{n} ({c:,})" for n, c in coldest))
            out("-" * 54)

        if n_draws == 1 and total_won > 0:
            out(f"\nYou won ${total_won:,.2f} on this draw!")
        elif total_won > 0:
            out(f"\nTotal winnings over {n_draws:,} draws: ${total_won:,.2f}")
        else:
            out("\nNo winning tiers this time. Run again for new numbers and more draws.")

        out("\nSimulate again? (y/n): ", end="")
        if input().strip().lower() != "y":
            break
    out("Thanks for playing!")


if __name__ == "__main__":
    main()
