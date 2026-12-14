import random

TOWNS = ["Dordoi", "Osh Bazaar", "Ala-Too Square", "Alamedin", "Orto-Sai"]

BASE_PRICES = {
    "Dordoi": {"phones": 150, "shoes": 80, "samsa": 10, "chak-chak": 25},
    "Osh Bazaar": {"phones": 170, "shoes": 70, "samsa": 12, "chak-chak": 20},
    "Ala-Too Square": {"phones": 200, "shoes": 110, "samsa": 20, "chak-chak": 35},
    "Alamedin": {"phones": 160, "shoes": 90, "samsa": 8, "chak-chak": 18},
    "Orto-Sai": {"phones": 190, "shoes": 120, "samsa": 15, "chak-chak": 30},
}

MAX_DAYS = 30
CARGO_LIMIT = 20


def new_player(name):
    return {
        "name": name,
        "coins": 500,
        "day": 1,
        "town": "Dordoi",
        "cargo": {"phones": 0, "shoes": 0, "samsa": 0, "chak-chak": 0},
    }


# Display a section heading
def show_heading(title):
    print("\n" + "=" * 42)
    print(f"{title:^42}")
    print("=" * 42)


# Show the player's status
def show_status(player):
    used = sum(player["cargo"].values())

    print("\n" + "-" * 42)
    print(f"  DAY {player['day']} / {MAX_DAYS}       LOCATION: {player['town'].upper()}")
    print("-" * 42)
    print(f"  Balance: {player['coins']} som")
    print(f"  Cargo:   {used}/{CARGO_LIMIT} items")

    for item, amount in player["cargo"].items():
        print(f"    {item:<12} {amount}")

    print("-" * 42)


def show_map(player):
    towns = TOWNS.copy()

    for i, town in enumerate(towns):
        if town == player["town"]:
            towns[i] = f"*{town}*"

    print("\n" + " --- ".join(towns))
    print("\n* Your current location is marked with asterisks.")

# Generate prices for the current town
def make_prices(town):
    prices = {}

    for item, base in BASE_PRICES[town].items():
        change = random.uniform(0.8, 1.2)
        prices[item] = round(base * change)

    return prices


# Display the market
def show_market(town, prices):
    show_heading(f"{town.upper()} MARKET")

    print(f"  {'GOOD':<16} {'PRICE':>10}")
    print("  " + "-" * 28)

    for item, price in prices.items():
        print(f"  {item:<16} {price:>7} som")

    print("  " + "-" * 28)


# Validate number input
def ask_number(message):
    while True:
        try:
            number = int(input(message))

            if number < 0:
                print("Please enter 0 or more.")
            else:
                return number

        except ValueError:
            print("Invalid input. Please enter a number.")


# Buy goods
def buy(player, prices):
    item = input("\nWhat do you want to buy? ").strip().lower()

    if item not in prices:
        print("This market does not sell that item.")
        return

    amount = ask_number(f"How many {item}? ")

    cost = amount * prices[item]
    space_left = CARGO_LIMIT - sum(player["cargo"].values())

    if cost > player["coins"]:
        print("You do not have enough som.")

    elif amount > space_left:
        print(f"You only have space for {space_left} more items.")

    else:
        player["coins"] -= cost
        player["cargo"][item] += amount

        print(f"\nPurchase successful!")
        print(f"  Item:  {item}")
        print(f"  Amount: {amount}")
        print(f"  Cost:   {cost} som")
        print(f"  Balance: {player['coins']} som")


# Sell goods
def sell(player, prices):
    item = input("\nWhat do you want to sell? ").strip().lower()

    if item not in player["cargo"]:
        print("Unknown item.")
        return

    if player["cargo"][item] == 0:
        print("You do not have this item in your cargo.")
        return

    amount = ask_number(f"How many {item}? ")

    if amount > player["cargo"][item]:
        print("You do not have that many items.")

    else:
        earnings = amount * prices[item]

        player["coins"] += earnings
        player["cargo"][item] -= amount

        print(f"\nSale successful!")
        print(f"  Item:    {item}")
        print(f"  Amount:  {amount}")
        print(f"  Earned:  {earnings} som")
        print(f"  Balance: {player['coins']} som")


# Handle road events
def road_event(player):
    chance = random.random()

    if chance < 0.15:
        lost = player["coins"] // 5
        player["coins"] -= lost
        print(f"\n[ROAD EVENT] Thieves! You lose {lost} som.")

    elif chance < 0.25:
        player["day"] += 1
        print("\n[ROAD EVENT] Heavy rain delays your journey by one day.")

    elif chance < 0.32:
        gift = random.randint(20, 60)
        player["coins"] += gift
        print(f"\n[ROAD EVENT] You help a traveller and receive {gift} som.")

    elif chance < 0.42:
        player["day"] += 1
        print("\n[ROAD EVENT] Traffic jam! You lose one extra day.")

    elif chance < 0.52:
        reward = random.randint(10, 40)
        player["coins"] += reward
        print(f"\n[ROAD EVENT] You find a good deal and earn {reward} som.")

    else:
        print("\nThe road was clear. No events today.")


# Travel to another town
def travel(player):
    show_heading("TRAVEL")

    print("Available destinations:\n")

    for number, town in enumerate(TOWNS, start=1):
        current = " (Current location)" if town == player["town"] else ""
        print(f"  {number}. {town}{current}")

    choice = ask_number("\nChoose a destination: ")

    if choice < 1 or choice > len(TOWNS):
        print("Invalid town number.")
        return False

    new_town = TOWNS[choice - 1]

    if new_town == player["town"]:
        print("You are already in this town.")
        return False

    current_position = TOWNS.index(player["town"])
    new_position = TOWNS.index(new_town)

    days = abs(new_position - current_position)

    player["day"] += days
    player["town"] = new_town

    print(f"\nYou arrived in {new_town}!")
    print(f"Travel duration: {days} day(s)")

    road_event(player)

    return True


# Calculate the final score
def final_score(player, prices):
    cargo_value = 0

    for item, amount in player["cargo"].items():
        cargo_value += amount * prices[item]

    return player["coins"] + cargo_value


# Save the score
def save_score(name, score):
    with open("high_scores.txt", "a") as file:
        file.write(f"{name},{score}\n")


# Display the top five scores
def show_high_scores():
    scores = []

    try:
        with open("high_scores.txt") as file:
            for line in file:
                try:
                    name, score = line.strip().split(",")
                    scores.append((int(score), name))
                except ValueError:
                    continue

    except FileNotFoundError:
        print("No high scores yet.")
        return

    scores.sort(reverse=True)

    show_heading("TOP 5 BAZAAR BOSSES")

    for rank, (score, name) in enumerate(scores[:5], start=1):
        print(f"  {rank}. {name:<16} {score:>8} som")


# Main game
def main():
    show_heading("BAZAAR BOSS")

    name = input("What is your name, merchant? ").strip()
    player = new_player(name)

    print(f"\nWelcome, {name}!")
    print("Your trading journey begins in Dordoi.")
    print("Starting balance: 500 som")

    prices = make_prices(player["town"])

    while player["day"] <= MAX_DAYS:
        
        show_map(player)
        show_status(player)
        

        print("\n  1. Visit Market")
        print("  2. Buy Goods")
        print("  3. Sell Goods")
        print("  4. Travel")
        print("  5. Quit")

        choice = input("\n  Select an option: ").strip()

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
            print("Invalid option. Please choose 1 to 5.")

    score = final_score(player, prices)

    show_heading("JOURNEY COMPLETE")

    print(f"  Merchant: {name}")
    print(f"  Final balance: {score} som")
    print(f"  Days used: {player['day']}")

    save_score(name, score)
    show_high_scores()


if __name__ == "__main__":
    main()