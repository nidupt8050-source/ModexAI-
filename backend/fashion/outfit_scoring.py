def calculate_outfit_score(items, occasion="casual"):
    if not items:
        return {
            "overall": 40.0,
            "breakdown": {"color": 40, "clothing": 40, "style": 40, "occasion": 40, "accessory": 40}
        }

    labels = [item["label"].lower() for item in items]
    num_items = len(items)

    # Base scores
    color_score = 65
    clothing_score = 60
    style_score = 60
    occasion_score = 70
    accessory_score = 50

    # Clothing variety bonus
    has_top = any(x in " ".join(labels) for x in ["shirt", "top", "t-shirt", "blouse", "sweater", "jacket"])
    has_bottom = any(x in " ".join(labels) for x in ["pants", "jeans", "trousers", "shorts", "skirt"])
    has_shoes = any("shoe" in l or "sneaker" in l for l in labels)
    has_outer = any(x in " ".join(labels) for x in ["jacket", "coat", "blazer"])

    if has_top and has_bottom:
        clothing_score += 15
    if has_shoes:
        accessory_score += 20
    if has_outer:
        style_score += 10
    if num_items >= 3:
        style_score += 8

    # Occasion adjustment
    if occasion == "formal" and has_outer:
        occasion_score += 15
    elif occasion == "casual" and has_shoes:
        occasion_score += 10

    # Color variety (simple)
    all_colors = []
    for item in items:
        for c in item.get("colors", []):
            all_colors.append(c["hex"])
    unique_colors = len(set(all_colors))
    if 2 <= unique_colors <= 4:
        color_score += 15
    elif unique_colors > 5:
        color_score -= 10

    # Clamp scores
    color_score = max(40, min(95, color_score))
    clothing_score = max(40, min(95, clothing_score))
    style_score = max(40, min(95, style_score))
    occasion_score = max(40, min(95, occasion_score))
    accessory_score = max(40, min(95, accessory_score))

    overall = (
        color_score * 0.30 +
        clothing_score * 0.25 +
        style_score * 0.20 +
        occasion_score * 0.15 +
        accessory_score * 0.10
    )

    return {
        "overall": round(overall, 1),
        "breakdown": {
            "color": color_score,
            "clothing": clothing_score,
            "style": style_score,
            "occasion": occasion_score,
            "accessory": accessory_score
        }
    }