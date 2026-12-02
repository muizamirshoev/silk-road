import random

TOWNS = ["Kashgar", "Tash Rabat", "Naryn", "Osh", "Samarkand"]
BASE_PRICES = {
 "Dordoi": {"phones": 40, "shoes": 15, "samsa": 60, "chack-chack": 35},
 "Osh Bazaar": {"phones": 55, "shoes": 20, "samsa": 70, "chack-chack": 25},
 "Ala-Too Square": {"phones": 65, "shoes": 25, "samsa": 80, "chack-chack": 15},
 "Alamedin": {"phones": 75, "shoes": 30, "samsa": 65, "chack-chack": 30},
 "Orto-Sai": {"phones": 90, "shoes": 35, "samsa": 50, "chack-chack": 45},
}
MAX_DAYS = 30
CARGO_LIMIT = 20

def new_player(name):
    return {
    "name": name,
    "coins": 500,
    "day": 1,
    "town": "Naryn",
    "cargo": {"phones": 0, "shoes": 0, "samsa": 0, "chack-chack": 0},
}


def show_status(player):
    print(f"\n--- Day {player['day']} of {MAX_DAYS} | {player['town']} ---")
    print(f"Coins: {player['coins']}")
    used = sum(player["cargo"].values())
    print(f"Cargo ({used}/{CARGO_LIMIT}):", end=" ")

    for item, amount in player["cargo"].items():
        print(f"{item}={amount}", end=" ")
    print()

def make_prices(town):
    if make_prices(town):
        prices = {}
        for item, base in BASE_PRICES[town].items():
            change = random.uniform(0.8, 1.2)
            prices[item] = round(base * change)
    return prices

def main():
    print("=" * 40)
    print(" SILK ROAD TRADER")
    print("=" * 40)
    name = input("What is your name, merchant? ")
    player = new_player(name)
    print(f"Welcome, {name}! You start in Naryn with {player['coins']} coins.")

    while player["day"] <= MAX_DAYS:
        show_status(player)
        print("1. Market 2. Buy 3. Sell 4. Travel 5. Quit")
        choice = input("> ").strip()

        if choice == "5":
            break
        elif choice in ["1", "2", "3", "4"]:
            print("Coming soon!")
        else:
            print("Please choose 1 to 5.")
    print("The journey is over!")

if __name__ == "__main__":
    main()
