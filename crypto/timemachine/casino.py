from secrets import randbelow
# from secret import timeTravel

def timeTravel(n):
    global a, b, p, x
    x = (pow(a, n, p)*x + b*(pow(a, n, p)-1)*pow(a-1, -1, p)) % p
    returns

p = 2130337643528270306387356032104289214620487502002904523608734120755633244823
a = randbelow(p)
b = randbelow(p)
x = randbelow(p)


# print(f"{a=}")
# print(f"{b=}")
def roulette():
    global x
    for i in range(30):
        canoe = randbelow(x)
        guess = int(input(f"Guess {i+1}\n>> "))
        if guess != canoe:
            print(f"Ah tough. The ball fell in canoe {canoe}/{x}. You're broke now.")
            return False
    return True

def blackjack():
    print("Dealer Cards: 10, ?")
    print("Your Cards: 7, 8")
    print("You have 15. Do you want to hit or stand?")
    choice = input(">> ")
    if choice == "hit":
        print("You drew a K. You have 25. You lose.")
    else:
        print("You stand with 15. Dealer reveals Ace. Dealer has 21. You lose.")

YEAR = 2026
MONEY = 0
while True:
    print(f"Money: {MONEY}\n1. Farm money\n2. Time travel\n3. ALL IN ON 30 ROULETTE\n4. BlackJack\n5. Buy Flag\n6. Wait One Year\n7. Exit")
    choice = int(input(">> "))
    if choice == 1:
        MONEY += 1
        print("You farmed 1 money. Total money:", MONEY)
    elif choice == 2:
        n = int(input("Tardis zip me this many years to the future:\n>> "))
        print("ALLONS-Y!")
        timeTravel(n)
        YEAR += n
        print("Welcome to the Year", YEAR)
    elif choice == 3:
        if MONEY < 1:
            print("Buddy, you're broke. Go back to the mines.")
            continue
        print(f'{x = }')
        if roulette():
            print("OMG NO WAY HOW")
            MONEY += 1000000000000
        else:
            MONEY = 0
    elif choice == 4:
        blackjack()
    elif choice == 5:
        if MONEY >= 1000000000000:
            print("bctf{REDACTED}")
            exit()
        else:
            print("You don't have enough money to buy the flag.")
    elif choice == 6:
        print("You waited one year. The casino's rng changes to prevent rng attacks on past states.")
        x = (a * x + b) % p
    else:
        print("You leave the time-casino. All your money is forfeit as time travel is not free.")
        exit()