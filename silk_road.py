import random
import textwrap

# ---------- Game data ----------

TOWNS = ["Dordoi", "Osh Bazaar", "Ala-Too Square", "Alamedin", "Orto-Sai"]
START_TOWN = "Ala-Too Square"

BASE_PRICES = {
    "Dordoi":         {"phones": 120, "shoes": 30, "samsa": 15, "chak-chak": 10, "manty": 12, "apples": 8},
    "Osh Bazaar":     {"phones": 150, "shoes": 40, "samsa": 20, "chak-chak": 15, "manty": 15, "apples": 10},
    "Ala-Too Square": {"phones": 180, "shoes": 25, "samsa": 25, "chak-chak": 20, "manty": 20, "apples": 6},
    "Alamedin":       {"phones": 100, "shoes": 45, "samsa": 30, "chak-chak": 25, "manty": 10, "apples": 14},
    "Orto-Sai":       {"phones": 160, "shoes": 35, "samsa": 12, "chak-chak": 30, "manty": 18, "apples": 5},
}

MAX_DAYS = 30
CARGO_LIMIT = 20
WIDTH = 44


# ---------- Console output helpers ----------

def title(text):
    """Print a big centred title with borders."""
    print("\n" + "=" * WIDTH)
    print(f"{text:^{WIDTH}}")
    print("=" * WIDTH)


def section(text):
    """Print a small section heading."""
    print(f"\n--- {text} " + "-" * (WIDTH - len(text) - 5))


def box_line(text=""):
    """Print one line inside a reply box."""
    print(f"| {text:<{WIDTH - 4}} |")


def ask(prompt):
    """Show a question in a double-line box and return what the player typed."""
    print()
    print("+" + "=" * (WIDTH - 2) + "+")
    answer = input(f"| {prompt}")
    print("+" + "=" * (WIDTH - 2) + "+")
    return answer


def reply(message, tag=""):
    """Show a game reply in a single-line box, with space around it."""
    lines = textwrap.wrap(f"{tag} {message}", WIDTH - 4)
    print()
    print("+" + "-" * (WIDTH - 2) + "+")
    for line in lines:
        box_line(line)
    print("+" + "-" * (WIDTH - 2) + "+")


def ok(message):
    reply(message, "[+]")


def error(message):
    reply(message, "[!]")


def event(message):
    reply(message, "[*]")


# ---------- Player and display ----------

def new_player(name):
    """Create the starting player record."""
    return {
        "name": name,
        "coins": 500,
        "day": 1,
        "town": START_TOWN,
        "cargo": {item: 0 for item in BASE_PRICES[START_TOWN]},
        "visited": {START_TOWN},
        "achievements": [],
    }


def show_status(player):
    """Print a status box with the day, town, coins and cargo."""
    used = sum(player["cargo"].values())
    print()
    print("+" + "-" * (WIDTH - 2) + "+")
    box_line(f"Day {player['day']:>2} of {MAX_DAYS}      {player['town']}")
    box_line(f"Coins: {player['coins']}")
    box_line(f"Cargo: {used}/{CARGO_LIMIT} items")
    for item, amount in player["cargo"].items():
        if amount > 0:
            box_line(f"   {item:<10} {amount:>3}")
    print("+" + "-" * (WIDTH - 2) + "+")


def show_menu():
    print("  [1] Market   [2] Buy   [3] Sell   [4] Travel   [5] Quit")


def show_market(town, prices):
    """Print the market prices in the current town."""
    section(f"Market in {town}")
    for item, price in prices.items():
        print(f"  {item:<12} {price:>5} coins")


# ---------- Route and map ----------

def travel_days(from_town, to_town):
    """Number of days between two towns on the route."""
    return abs(TOWNS.index(to_town) - TOWNS.index(from_town))


def show_map(player):
    """Draw the route as a vertical map inside a box."""
    section("Route map")
    rows = []
    last = len(TOWNS) - 1
    for i, town in enumerate(TOWNS):
        if town == player["town"]:
            rows.append(f"> {town}  (you are here)")
        else:
            rows.append(f"  {town}")
        if i < last:
            days = travel_days(town, TOWNS[i + 1])
            rows.append("  |")
            rows.append(f"  | {days} day(s)")
    print("+" + "-" * (WIDTH - 2) + "+")
    for row in rows:
        box_line(row)
    print("+" + "-" * (WIDTH - 2) + "+")


# ---------- Prices and input ----------

def make_prices(town):
    """Return new prices for a town, up to 20% above or below base."""
    prices = {}
    for item, base in BASE_PRICES[town].items():
        change = random.uniform(0.8, 1.2)
        prices[item] = round(base * change)
    return prices


def ask_number(message):
    """Keep asking until the player enters a whole number of 0 or more."""
    while True:
        try:
            number = int(ask(message))
            if number < 0:
                error("Please enter 0 or more.")
            else:
                return number
        except ValueError:
            error("That is not a number. Try again.")


# ---------- Trading ----------

def buy(player, prices):
    """Buy goods if the player has enough coins and cargo space."""
    item = ask("What do you want to buy? ").strip().lower()
    if item not in prices:
        error("This market does not sell that.")
        return

    amount = ask_number(f"How many {item}? ")
    cost = amount * prices[item]
    space_left = CARGO_LIMIT - sum(player["cargo"].values())

    if cost > player["coins"]:
        error("You do not have enough coins.")
    elif amount > space_left:
        error(f"Your horse can only carry {space_left} more.")
    else:
        player["coins"] -= cost
        player["cargo"][item] += amount
        ok(f"Bought {amount} {item} for {cost} coins.")


def sell(player, prices):
    """Sell goods the player is carrying at the current market price."""
    item = ask("What do you want to sell? ").strip().lower()
    if item not in player["cargo"]:
        error("You do not have that item.")
        return

    amount = ask_number(f"How many {item}? ")
    if amount > player["cargo"][item]:
        error(f"You only have {player['cargo'][item]} {item}.")
        return

    earned = amount * prices[item]
    player["coins"] += earned
    player["cargo"][item] -= amount
    ok(f"Sold {amount} {item} for {earned} coins.")


# ---------- Travel and events ----------

def road_event(player):
    """Maybe trigger a random event on the way between towns."""
    chance = random.random()

    if chance < 0.15:
        lost = player["coins"] // 5
        player["coins"] -= lost
        event(f"Pickpockets in the crowd take {lost} coins!")

    elif chance < 0.25:
        player["day"] += 1
        event("A traffic jam! You lose one extra day.")

    elif chance < 0.32:
        gift = random.randint(20, 60)
        player["coins"] += gift
        event(f"A customer buys a tip from you. +{gift} coins.")

    elif chance < 0.37:
        # Own event 1: rain soaks some samsa
        lost = min(2, player["cargo"]["samsa"])
        player["cargo"]["samsa"] -= lost
        event(f"Rain soaks the samsa! You lose {lost} samsa.")

    elif chance < 0.42:
        # Own event 2: a shoe seller gives 40 coins as thanks
        player["coins"] += 40
        event("A shoe seller gives you 40 coins as thanks.")


def travel(player):
    """Show the map, let the player pick a town, move there and update the day."""
    show_map(player)

    section("Where to?")
    for number, town in enumerate(TOWNS, start=1):
        days = travel_days(player["town"], town)
        if town == player["town"]:
            print(f"  {number}. {town}  (you are here)")
        else:
            print(f"  {number}. {town}  ({days} day(s) away)")

    choice = ask_number("Your choice > ")
    if choice < 1 or choice > len(TOWNS):
        error("There is no town with that number.")
        return False

    destination = TOWNS[choice - 1]
    if destination == player["town"]:
        error("You are already in that town.")
        return False

    days = travel_days(player["town"], destination)
    player["day"] += days
    player["town"] = destination
    player["visited"].add(destination)
    ok(f"You travel to {destination} in {days} day(s).")
    road_event(player)
    return True


# ---------- Achievements (bonus challenge) ----------

def check_achievements(player):
    """Unlock any achievement the player has just earned."""
    if "First profit" not in player["achievements"] and player["coins"] > 500:
        player["achievements"].append("First profit")
        event("Achievement unlocked: First profit!")

    if ("Visited every town" not in player["achievements"]
            and len(player["visited"]) == len(TOWNS)):
        player["achievements"].append("Visited every town")
        event("Achievement unlocked: Visited every town!")


def show_achievements(player):
    """Print the achievements the player earned."""
    section("Achievements")
    if not player["achievements"]:
        print("  None yet.")
    for name in player["achievements"]:
        print(f"  * {name}")


# ---------- Scoring ----------

def final_score(player, prices):
    """Coins plus the value of the cargo at the current prices."""
    total = player["coins"]
    for item, amount in player["cargo"].items():
        total += amount * prices[item]
    return total


def save_score(name, score):
    """Append the player's score to the high score file."""
    with open("high_scores.txt", "a") as file:
        file.write(f"{name},{score}\n")


def show_high_scores():
    """Print the top 5 scores from the file."""
    scores = []
    try:
        with open("high_scores.txt") as file:
            for line in file:
                name, score = line.strip().split(",")
                scores.append((int(score), name))
    except FileNotFoundError:
        print("  No high scores yet.")
        return

    scores.sort(reverse=True)
    section("Top 5 Merchants")
    for rank, (score, name) in enumerate(scores[:5], start=1):
        print(f"  {rank}. {name:<12} {score:>6} coins")


# ---------- Main game ----------

def main():
    title("BAZAAR BOSS")

    name = ask("What is your name, merchant? ")
    player = new_player(name)
    ok(f"Welcome, {name}! You start in {START_TOWN} with {player['coins']} coins.")

    prices = make_prices(player["town"])

    while player["day"] <= MAX_DAYS:
        show_status(player)
        show_menu()
        choice = ask("Choose 1-5 > ").strip()

        if choice == "1":
            show_market(player["town"], prices)
        elif choice == "2":
            buy(player, prices)
        elif choice == "3":
            sell(player, prices)
        elif choice == "4":
            if travel(player):
                prices = make_prices(player["town"])
        elif choice == "5":
            break
        else:
            error("Please choose 1 to 5.")

        check_achievements(player)

    score = final_score(player, prices)
    title("GAME OVER")
    ok(f"{name}, your final fortune is {score} coins.")
    show_achievements(player)
    save_score(name, score)
    show_high_scores()
    print()


if __name__ == "__main__":
    main()