from app.database import SessionLocal
from app.models import Pass

PASSES = [
    {
        "code": "explorer",
        "name": "Explorer Pass",
        "tagline": "Explore. Discover. Belong.",
        "price": 0,
        "voucher_value": 0,
        "sort_order": 1,
        "description": (
            "Designed for anyone who simply wants to experience Demo Day — "
            "maximum accessibility and foot traffic."
        ),
        "includes": [
            "General venue access",
            "Public exhibition areas & student project booths",
            "Games & creative activities",
            "Public areas of Kohi Village",
            "Main Stage public sessions",
            "Cantaball Final",
            "Awards",
            "Public entertainment & performances",
        ],
        "excludes": [
            "Creator/Investor Lounge",
            "Restricted Creator/Investor sessions",
            "VVIP areas",
        ],
        "redemption_note": "",
        "capacity": None,
    },
    {
        "code": "community",
        "name": "Community Pass",
        "tagline": "Experience More.",
        "price": 1000,
        "voucher_value": 1000,
        "sort_order": 2,
        "description": (
            "The entry-level paid experience — the best way to experience "
            "more of Demo Day without committing to the full premium "
            "experience."
        ),
        "includes": [
            "Everything in the Explorer Pass",
            "General venue, exhibition & games/creative activities",
            "Kohi Village access",
            "Main Stage public programme",
            "Cantaball & Awards",
            "Selected enhanced audience areas",
            "Kohi Dojo experience/benefits per the redemption structure",
        ],
        "excludes": [
            "Creator/Investor Lounge",
            "Restricted Creator/Investor sessions",
            "VVIP areas",
        ],
        "redemption_note": (
            "Your ₦1,000 voucher can be redeemed at Kohi Dojo and "
            "participating Kohi Village stalls as part of the Kohi Dojo "
            "experience."
        ),
        "capacity": None,
    },
    {
        "code": "creator_investor",
        "name": "Creator / Investor Pass",
        "tagline": "Create. Connect. Invest.",
        "price": 2000,
        "voucher_value": 2000,
        "sort_order": 3,
        "description": (
            "The important networking pass — this is where Demo Day begins "
            "transitioning from student exhibition into investment and "
            "ecosystem building."
        ),
        "includes": [
            "Everything in the Community Pass",
            "Exclusive access to the Creator/Investor Lounge Series (Main Stage)",
            "Creator conversations & investor networking",
            "Student founder introductions",
            "Industry conversations & special guest discussions",
            "Access to selected networking sessions",
        ],
        "excludes": [
            "VVIP seating & priority access",
            "Dedicated VVIP hospitality",
            "Stakeholder networking",
        ],
        "redemption_note": (
            "Redeem your ₦2,000 voucher across Kohi Village while enjoying "
            "full Creator/Investor Lounge access."
        ),
        "capacity": None,
    },
    {
        "code": "vvip",
        "name": "VVIP / Stakeholder Pass",
        "tagline": "The Inner Circle.",
        "price": 10000,
        "voucher_value": 10000,
        "sort_order": 4,
        "description": (
            "Reserved for major stakeholders, investors, government "
            "representatives, sponsors, industry leaders, special guests and "
            "strategic partners — less a ticket, more an invitation into the "
            "ecosystem being built around Flow!"
        ),
        "includes": [
            "Everything in the Creator/Investor Pass",
            "Premium access & VVIP seating",
            "Priority access throughout the day",
            "Stakeholder networking",
            "Special guest interactions",
            "Dedicated hospitality",
            "Selected private sessions",
        ],
        "excludes": [],
        "redemption_note": (
            "Redeem your ₦10,000 voucher anywhere inside Kohi Village, plus "
            "enjoy dedicated VVIP hospitality throughout Demo Day."
        ),
        "capacity": None,
    },
]


def seed_passes() -> None:
    db = SessionLocal()
    try:
        existing = {p.code: p for p in db.query(Pass).all()}
        new_codes = {data["code"] for data in PASSES}
        for data in PASSES:
            if data["code"] in existing:
                p = existing[data["code"]]
                for key, value in data.items():
                    setattr(p, key, value)
            else:
                db.add(Pass(**data))
        for code, p in existing.items():
            if code not in new_codes:
                p.is_active = False
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed_passes()
    print("Seeded passes.")
