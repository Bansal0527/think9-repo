"""Seed realistic multi-brand Indian consumer feedback for the POC."""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

from src.models import FeedbackChannel, RawFeedback

BRANDS = {
    "AuraGlow": {
        "category": "skincare",
        "skus": ["Vitamin C Serum 30ml", "Niacinamide Gel 50ml", "SPF50 Sunscreen"],
    },
    "PureSip": {
        "category": "beverages",
        "skus": ["Amla Fizz 250ml", "Tulsi Green Tea", "Protein Shake Chocolate"],
    },
    "NestWell": {
        "category": "home",
        "skus": ["Enzyme Laundry Pods", "Citrus Floor Cleaner", "Bamboo Dish Brush"],
    },
    "FitFuel": {
        "category": "nutrition",
        "skus": ["Whey Isolate 1kg", "Creatine Monohydrate", "Daily Multivitamin"],
    },
    "SoftPaws": {
        "category": "pet",
        "skus": ["Grain-Free Cat Food", "Dental Chew Sticks", "Pet Shampoo Mild"],
    },
}

# Hand-crafted samples spanning defects, packaging, praise, and growth hooks.
SAMPLES: list[dict] = [
    # AuraGlow — quality / formula
    {
        "brand": "AuraGlow",
        "sku": "Vitamin C Serum 30ml",
        "channel": "review",
        "rating": 1.0,
        "text": "Bottle arrived with serum leaked all over the box. Cap seal was broken. Second time this happened in a month.",
        "days_ago": 1,
    },
    {
        "brand": "AuraGlow",
        "sku": "Vitamin C Serum 30ml",
        "channel": "support_chat",
        "rating": None,
        "text": "Hi, my serum turned yellow-brown within 2 weeks of opening. Is that normal? Skin feels sticky now.",
        "days_ago": 2,
    },
    {
        "brand": "AuraGlow",
        "sku": "Niacinamide Gel 50ml",
        "channel": "review",
        "rating": 2.0,
        "text": "Texture is watery compared to last batch. Feels diluted. Please check QC.",
        "days_ago": 3,
    },
    {
        "brand": "AuraGlow",
        "sku": "SPF50 Sunscreen",
        "channel": "social",
        "rating": None,
        "text": "@AuraGlow love the finish but please launch a tinted version for Indian skin tones — so many DMs asking for this!",
        "days_ago": 1,
    },
    {
        "brand": "AuraGlow",
        "sku": "SPF50 Sunscreen",
        "channel": "review",
        "rating": 5.0,
        "text": "Best non-white-cast sunscreen I've used in humid Mumbai weather. Rebuying already.",
        "days_ago": 4,
    },
    {
        "brand": "AuraGlow",
        "sku": "Vitamin C Serum 30ml",
        "channel": "review",
        "rating": 1.0,
        "text": "Leakage again. Outer carton wet. Packaging seal quality is terrible.",
        "days_ago": 0,
    },
    # PureSip
    {
        "brand": "PureSip",
        "sku": "Amla Fizz 250ml",
        "channel": "review",
        "rating": 2.0,
        "text": "Can is dented and drink tastes metallic. Expiry is fine but flavour is off.",
        "days_ago": 1,
    },
    {
        "brand": "PureSip",
        "sku": "Amla Fizz 250ml",
        "channel": "review",
        "rating": 1.0,
        "text": "Opened can and foam smelled like chemicals. Not drinking this. Want refund.",
        "days_ago": 2,
    },
    {
        "brand": "PureSip",
        "sku": "Tulsi Green Tea",
        "channel": "email",
        "rating": None,
        "text": "Tea bags arrived crushed. Outer pouch zip doesn't seal properly so tea goes stale.",
        "days_ago": 5,
    },
    {
        "brand": "PureSip",
        "sku": "Protein Shake Chocolate",
        "channel": "review",
        "rating": 4.0,
        "text": "Taste is great but please make a smaller 200ml trial pack for first-time buyers.",
        "days_ago": 3,
    },
    {
        "brand": "PureSip",
        "sku": "Protein Shake Chocolate",
        "channel": "social",
        "rating": None,
        "text": "Would buy weekly if you had a subscription with auto-delivery. Hint hint @PureSip",
        "days_ago": 2,
    },
    {
        "brand": "PureSip",
        "sku": "Amla Fizz 250ml",
        "channel": "support_chat",
        "rating": None,
        "text": "Third can this week with a weird aftertaste. Batch code AF-2408 on bottom.",
        "days_ago": 0,
    },
    # NestWell
    {
        "brand": "NestWell",
        "sku": "Enzyme Laundry Pods",
        "channel": "review",
        "rating": 1.0,
        "text": "Pod didn't dissolve in cold water wash. Left white residue on black clothes. Ruined two kurtas.",
        "days_ago": 1,
    },
    {
        "brand": "NestWell",
        "sku": "Enzyme Laundry Pods",
        "channel": "review",
        "rating": 2.0,
        "text": "Same dissolve issue in Delhi winter — pods stay half solid. Packaging says works in cold water.",
        "days_ago": 2,
    },
    {
        "brand": "NestWell",
        "sku": "Citrus Floor Cleaner",
        "channel": "support_chat",
        "rating": None,
        "text": "Bottle nozzle is clogged out of the box. Can't spray. Seen this on 2 bottles.",
        "days_ago": 4,
    },
    {
        "brand": "NestWell",
        "sku": "Bamboo Dish Brush",
        "channel": "review",
        "rating": 5.0,
        "text": "Brush lasts longer than plastic ones. Please sell refill heads separately — I'd buy every month.",
        "days_ago": 6,
    },
    {
        "brand": "NestWell",
        "sku": "Enzyme Laundry Pods",
        "channel": "social",
        "rating": None,
        "text": "Anyone else finding NestWell pods not dissolving? Thought it was just me.",
        "days_ago": 1,
    },
    # FitFuel
    {
        "brand": "FitFuel",
        "sku": "Whey Isolate 1kg",
        "channel": "review",
        "rating": 1.0,
        "text": "Seal was already open when parcel arrived. Scoop missing. Feels unsafe.",
        "days_ago": 0,
    },
    {
        "brand": "FitFuel",
        "sku": "Whey Isolate 1kg",
        "channel": "review",
        "rating": 2.0,
        "text": "Clumpy powder, mixes poorly. Previous tub was fine — this batch feels different.",
        "days_ago": 3,
    },
    {
        "brand": "FitFuel",
        "sku": "Creatine Monohydrate",
        "channel": "email",
        "rating": None,
        "text": "Label says 100 servings but jar has maybe 70. Net weight seems short.",
        "days_ago": 4,
    },
    {
        "brand": "FitFuel",
        "sku": "Daily Multivitamin",
        "channel": "review",
        "rating": 5.0,
        "text": "No aftertaste, easy to swallow. Gym friends keep asking where I got these.",
        "days_ago": 5,
    },
    {
        "brand": "FitFuel",
        "sku": "Whey Isolate 1kg",
        "channel": "social",
        "rating": None,
        "text": "Please launch unflavoured whey for home cooks who add to smoothies — huge ask in community.",
        "days_ago": 2,
    },
    {
        "brand": "FitFuel",
        "sku": "Whey Isolate 1kg",
        "channel": "support_chat",
        "rating": None,
        "text": "Courier left package in sun for hours. Powder smells weird now. Safety concern.",
        "days_ago": 1,
    },
    # SoftPaws
    {
        "brand": "SoftPaws",
        "sku": "Grain-Free Cat Food",
        "channel": "review",
        "rating": 1.0,
        "text": "Cat had vomiting after switching. Bag had crushed kibble and oily smell. Batch SP-GF-081.",
        "days_ago": 1,
    },
    {
        "brand": "SoftPaws",
        "sku": "Grain-Free Cat Food",
        "channel": "support_chat",
        "rating": None,
        "text": "Two cats refuse to eat new bag. Old formula was fine. Did you change recipe?",
        "days_ago": 2,
    },
    {
        "brand": "SoftPaws",
        "sku": "Dental Chew Sticks",
        "channel": "review",
        "rating": 2.0,
        "text": "Sticks arrived broken into powder. Outer pouch has no cushioning.",
        "days_ago": 3,
    },
    {
        "brand": "SoftPaws",
        "sku": "Pet Shampoo Mild",
        "channel": "review",
        "rating": 4.0,
        "text": "Gentle on skin but scent is too strong. Please offer unscented for sensitive pets.",
        "days_ago": 4,
    },
    {
        "brand": "SoftPaws",
        "sku": "Grain-Free Cat Food",
        "channel": "social",
        "rating": None,
        "text": "SoftPaws — would pay premium for a subscription with vet nutrition consult included.",
        "days_ago": 5,
    },
    # Cross-brand packaging / shipping themes
    {
        "brand": "AuraGlow",
        "sku": "Niacinamide Gel 50ml",
        "channel": "review",
        "rating": 2.0,
        "text": "Flipkart delivery crushed the box. Bottle cracked. Need better protective packaging for glass.",
        "days_ago": 2,
    },
    {
        "brand": "PureSip",
        "sku": "Tulsi Green Tea",
        "channel": "review",
        "rating": 3.0,
        "text": "Delivery took 9 days to Bangalore. Product ok but logistics is slow vs competitors.",
        "days_ago": 6,
    },
    {
        "brand": "NestWell",
        "sku": "Citrus Floor Cleaner",
        "channel": "review",
        "rating": 5.0,
        "text": "Smell is fresh and floors actually stay less sticky. Buying for my entire housing society.",
        "days_ago": 7,
    },
    {
        "brand": "FitFuel",
        "sku": "Daily Multivitamin",
        "channel": "support_chat",
        "rating": None,
        "text": "Agent took 3 days to reply on WhatsApp. Still waiting on replacement for damaged bottle.",
        "days_ago": 3,
    },
    {
        "brand": "SoftPaws",
        "sku": "Pet Shampoo Mild",
        "channel": "email",
        "rating": None,
        "text": "Price jumped 30% vs last order with no notice. Feels unfair for loyal customers.",
        "days_ago": 2,
    },
    {
        "brand": "AuraGlow",
        "sku": "SPF50 Sunscreen",
        "channel": "review",
        "rating": 1.0,
        "text": "Caused breakout around mouth. Ingredients list mentions fragrance — please make fragrance-free.",
        "days_ago": 1,
    },
    {
        "brand": "PureSip",
        "sku": "Protein Shake Chocolate",
        "channel": "review",
        "rating": 2.0,
        "text": "Separated liquid on top after 1 day in fridge. Looks spoiled even before expiry.",
        "days_ago": 0,
    },
    {
        "brand": "NestWell",
        "sku": "Enzyme Laundry Pods",
        "channel": "email",
        "rating": None,
        "text": "Child safety: pouch opens too easily. Please add child-lock zip like detergent brands do.",
        "days_ago": 1,
    },
    {
        "brand": "FitFuel",
        "sku": "Creatine Monohydrate",
        "channel": "review",
        "rating": 5.0,
        "text": "Mixes clean, no bloating. Please add a travel sachet pack for gym bag — I'd take 2 on trips.",
        "days_ago": 4,
    },
    {
        "brand": "SoftPaws",
        "sku": "Dental Chew Sticks",
        "channel": "review",
        "rating": 5.0,
        "text": "Dog's breath improved in a week. Vet noticed. This is a repurchase for sure.",
        "days_ago": 8,
    },
]


def build_raw_feedback() -> list[RawFeedback]:
    now = datetime.utcnow()
    items: list[RawFeedback] = []
    for i, sample in enumerate(SAMPLES, start=1):
        items.append(
            RawFeedback(
                id=f"fb-{i:03d}",
                brand=sample["brand"],
                sku=sample["sku"],
                channel=FeedbackChannel(sample["channel"]),
                text=sample["text"],
                rating=sample.get("rating"),
                created_at=now - timedelta(days=sample["days_ago"], hours=i % 5),
                region="IN",
                language="en",
            )
        )
    return items


def write_seed(path: Path | None = None) -> Path:
    path = path or Path(__file__).resolve().parent.parent / "data" / "sample_feedback.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [item.model_dump(mode="json") for item in build_raw_feedback()]
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


if __name__ == "__main__":
    out = write_seed()
    print(f"Wrote {len(SAMPLES)} feedback items → {out}")
