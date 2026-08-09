from app.database import SessionLocal
from app.models import Pass

PASSES = [
    {
        "code": "explorer",
        "name": "Explorer Pass",
        "tagline": "Perfect for anyone who wants to visit Demo Day and explore.",
        "price": 0,
        "voucher_value": 0,
        "sort_order": 1,
        "description": (
            "Perfect for: Anyone who wants to visit Demo Day, experience the "
            "atmosphere, explore exhibitions and discover what LearnFactory and "
            "NueLuks Studio are building."
        ),
        "includes": [
            "Entry into Demo Day",
            "Access to Exhibition Village",
            "Access to Innovation Booths",
            "Access to Sponsor Booths",
            "Access to Marketplace",
            "Access to Kohi Village",
            "Access to Photo Spots",
            "Opportunity to register interest for future programs",
        ],
        "excludes": [
            "Reserved seating at the Main Stage",
            "Redeemable refreshments",
            "Networking Lounge",
            "Merchandise discounts",
            "Priority seating",
        ],
        "redemption_note": "",
        "capacity": None,
    },
    {
        "code": "community",
        "name": "Community Pass",
        "tagline": "Come for the experience.",
        "price": 2000,
        "voucher_value": 2000,
        "sort_order": 2,
        "description": (
            "Designed for visitors who want to enjoy Demo Day while also "
            "supporting the event."
        ),
        "includes": [
            "Everything in the Explorer Pass",
            "One redeemable refreshment voucher",
            "Reserved Community Seating",
            "Demo Day souvenir wristband",
            "Priority access to selected activities",
        ],
        "excludes": [],
        "redemption_note": (
            "Your digital voucher can be redeemed at any participating stall "
            "inside Kohi Village. Choose any item(s) worth ₦2,000 — coffee, "
            "healthy tea, juice, sandwich, buns, pastries, or combo meals. If "
            "your order exceeds ₦2,000, simply pay the balance."
        ),
        "capacity": None,
    },
    {
        "code": "creator",
        "name": "Creator Pass",
        "tagline": "For creators, dreamers and builders.",
        "price": 5000,
        "voucher_value": 5000,
        "sort_order": 3,
        "description": "Designed for people who want a richer Demo Day experience.",
        "includes": [
            "Everything in Community Pass",
            "Refreshment voucher worth ₦5,000",
            "Premium Reserved Seating",
            "Priority Check-in",
            "Merchandise Discount",
            "Exclusive Creator Badge",
            "Access to Creator Networking Session",
        ],
        "excludes": [],
        "redemption_note": (
            "Redeem your ₦5,000 voucher at any Kohi Village stall. Mix and "
            "match food and drinks however you like — coffee + sandwich + "
            "juice, tea + pastries + shawarma, or any equivalent combination."
        ),
        "capacity": None,
    },
    {
        "code": "innovation",
        "name": "Innovation Pass",
        "tagline": "The complete Demo Day experience.",
        "price": 10000,
        "voucher_value": 10000,
        "sort_order": 4,
        "description": (
            "Designed for founders, professionals, sponsors, investors and "
            "guests who want full access."
        ),
        "includes": [
            "Everything in Creator Pass",
            "Refreshment voucher worth ₦10,000",
            "VIP Seating",
            "Fast Track Entry",
            "Investor & Partner Networking",
            "Meet the Creators Session",
            "Behind-the-scenes Tour",
            "Limited Edition Demo Day Merchandise",
            "Professional Photo Opportunity",
            "Recognition on the Supporters Wall",
        ],
        "excludes": [],
        "redemption_note": (
            "Redeem your voucher at any stall inside Kohi Village. Buy food, "
            "buy drinks, purchase merchandise, or split the voucher across "
            "multiple vendors — everything is deducted digitally until the "
            "full ₦10,000 value is used."
        ),
        "capacity": None,
    },
    {
        "code": "founders",
        "name": "Founder's Pass",
        "tagline": "A limited pass for alumni, business owners, community leaders and supporters.",
        "price": 25000,
        "voucher_value": 25000,
        "sort_order": 5,
        "description": (
            "A limited pass aimed at alumni, business owners, community "
            "leaders, and supporters of Flow! Demo Day."
        ),
        "includes": [
            "Everything in the Innovation Pass",
            "Priority front-row seating",
            "Full ₦25,000 redeemable balance across Kohi Village",
            "Exclusive Demo Day gift box",
            "Meet-and-greet with the organizing team",
            "Recognition as a Founding Supporter of Flow! Demo Day 2026",
            "Early access to future Kohi Dojo and NueLuks Studio events",
        ],
        "excludes": [],
        "redemption_note": (
            "The entire ₦25,000 is redeemable within Kohi Village — split it "
            "across as many stalls as you like."
        ),
        "capacity": 30,
    },
]


def seed_passes() -> None:
    db = SessionLocal()
    try:
        existing = {p.code: p for p in db.query(Pass).all()}
        for data in PASSES:
            if data["code"] in existing:
                p = existing[data["code"]]
                for key, value in data.items():
                    setattr(p, key, value)
            else:
                db.add(Pass(**data))
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed_passes()
    print("Seeded passes.")
