"""
seed.py
Description: Builds a demo household for the class demo: four roommates with
             expenses, a payment, chores, groceries and events spread around today.
             Safe to re-run — it wipes the old demo (only @demo.test accounts) first.
Usage: cd backend && python seed.py
       (point DATABASE_URL at Render's external database URL to seed production)
Outputs: prints the demo logins
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from datetime import date, timedelta

from app.data import db, users
from app.services import auth, chores, events, expenses, groceries, households

DOMAIN = "@demo.test"
PASSWORD = "password123"
PEOPLE = [("will", "Will Godderz"), ("jaydee", "Jaydee Brown"), ("ethan", "Ethan Gao"), ("lea", "Lea Syed")]


def day(offset):
    return (date.today() + timedelta(days=offset)).isoformat()


def main():
    db.pool.open()
    db.init_schema()
    users.delete_by_email_suffix(DOMAIN)

    people = {}
    for key, name in PEOPLE:
        user, _ = auth.register(f"{key}{DOMAIN}", name, PASSWORD)
        people[key] = user
    will, jaydee, ethan, lea = (people[k] for k, _ in PEOPLE)
    ids = [u["id"] for u in people.values()]

    house = households.create(will, "1420 Ohio St.")
    for roommate in (jaydee, ethan, lea):
        households.join(roommate, house["join_code"])

    # money
    expenses.create(will, "December rent", "2400", day(0), will["id"], ids)
    expenses.create(jaydee, "Costco run", "86.40", day(-4), jaydee["id"], ids)
    expenses.create(ethan, "Internet (Nov)", "65", day(-10), ethan["id"], ids)
    expenses.create(lea, "Pizza night", "42.75", day(-2), lea["id"], [will["id"], ethan["id"], lea["id"]])
    expenses.create(will, "Electric bill (Oct)", "118.20", day(-35), will["id"], ids)
    expenses.record_payment(jaydee, jaydee["id"], will["id"], "29.55")

    # chores: one overdue, one done, the rest spread over the week
    for title, who, offset, done in [
        ("Take out trash", jaydee, -1, True),
        ("Clean bathroom", will, 0, False),
        ("Restock paper towels", ethan, -2, False),
        ("Vacuum living room", lea, 2, False),
        ("Wipe down kitchen", ethan, 4, False),
        ("Recycling to curb", will, 6, False),
        ("Mop the floors", jaydee, 9, False),
    ]:
        chore_id = chores.create(will, title, who["id"], day(offset))
        if done:
            chores.set_done(will, chore_id, True)

    # groceries: a couple already bought
    for name, who, bought in [
        ("Paper towels", jaydee, False),
        ("Dish soap", will, False),
        ("Eggs (dozen)", ethan, True),
        ("Oat milk", lea, False),
        ("Coffee beans", will, False),
        ("Trash bags", jaydee, True),
    ]:
        item_id = groceries.add(who, name)
        if bought:
            groceries.set_bought(who, item_id, True)

    # events
    for who, title, kind, offset, start, end in [
        (lea, "Finals quiet hours", "quiet", 1, "22:00", "08:00"),
        (lea, "Lea's sister visiting", "guest", 3, "18:00", None),
        (will, "End-of-semester party", "party", 4, "21:00", "01:00"),
        (ethan, "Landlord inspection", "other", 8, "10:00", "11:00"),
    ]:
        events.create(who, title, kind, day(offset), start, end)

    db.pool.close()
    print(f"Seeded '{house['name']}' (join code {house['join_code']})")
    for key, name in PEOPLE:
        print(f"  {name:<14} {key}{DOMAIN}  /  {PASSWORD}")


if __name__ == "__main__":
    main()
