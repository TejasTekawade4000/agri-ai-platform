import app.models

from app.db.session import SessionLocal

from app.models.rule_category import (
    RuleCategory
)

from app.models.severity_level import (
    SeverityLevel
)


db = SessionLocal()


# =====================================================
# RULE CATEGORIES
# =====================================================

rule_categories = [

    "weather_safety",

    "soil_health",

    "irrigation_quality",

    "night_metabolism",

    "disease_risk",

    "pest_risk",

    "nutrient_management",

    "irrigation_management"
]


# =====================================================
# SEVERITY LEVELS
# =====================================================

severity_levels = [

    "info",

    "warning",

    "critical",

    "emergency"
]


# =====================================================
# INSERT CATEGORIES
# =====================================================

for category_name in rule_categories:

    existing = db.query(
        RuleCategory
    ).filter(
        RuleCategory.name == category_name
    ).first()

    if not existing:

        category = RuleCategory(
            name=category_name
        )

        db.add(category)


# =====================================================
# INSERT SEVERITIES
# =====================================================

for severity_name in severity_levels:

    existing = db.query(
        SeverityLevel
    ).filter(
        SeverityLevel.level
        == severity_name
    ).first()

    if not existing:

        severity = SeverityLevel(
            level=severity_name
        )

        db.add(severity)


db.commit()

print("Master categories and severities seeded")