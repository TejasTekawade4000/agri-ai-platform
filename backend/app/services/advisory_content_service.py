from app.models.rule_advisory_content import (
    RuleAdvisoryContent
)


SUPPORTED_LANGUAGES = {
    "en",
    "mr"
}


def normalize_language(language):

    language = (
        language
        or "en"
    ).strip().lower()

    if language not in SUPPORTED_LANGUAGES:
        return "en"

    return language


def get_rule_advisory_content(
    db,
    rule_id,
    language="en"
):

    language = normalize_language(
        language
    )

    content = (
        db.query(
            RuleAdvisoryContent
        )
        .filter(
            RuleAdvisoryContent.rule_id == rule_id,
            RuleAdvisoryContent.language == language
        )
        .first()
    )

    # ==========================================
    # ENGLISH FALLBACK
    # ==========================================

    if (
        content is None
        and language != "en"
    ):

        content = (
            db.query(
                RuleAdvisoryContent
            )
            .filter(
                RuleAdvisoryContent.rule_id == rule_id,
                RuleAdvisoryContent.language == "en"
            )
            .first()
        )

    return content


def serialize_advisory_content(
    content
):

    if content is None:
        return None

    return {

        "language":
            content.language,

        "title":
            content.title,

        "summary":
            content.summary,

        "description":
            content.description,

        "recommended_action":
            content.recommended_action,

        "avoid_action":
            content.avoid_action,

        "why_it_matters":
            content.why_it_matters
    }


def enrich_farmer_item(
    db,
    rule_id,
    item,
    language="en"
):

    content = get_rule_advisory_content(
        db=db,
        rule_id=rule_id,
        language=language
    )

    item["language"] = normalize_language(
        language
    )

    # ==========================================
    # BACKWARD COMPATIBILITY
    # ==========================================

    if content is None:

        item["content_available"] = False

        item.setdefault(
            "summary",
            None
        )

        item.setdefault(
            "description",
            None
        )

        item.setdefault(
            "recommended_action",
            None
        )

        item.setdefault(
            "avoid_action",
            None
        )

        item.setdefault(
            "why_it_matters",
            None
        )

        return item


    # ==========================================
    # MULTILINGUAL CONTENT
    # ==========================================

    item["content_available"] = True

    # Keep old fields,
    # but upgrade title if translated content exists.

    item["title"] = content.title

    item["summary"] = (
        content.summary
    )

    item["description"] = (
        content.description
    )

    item["recommended_action"] = (
        content.recommended_action
    )

    item["avoid_action"] = (
        content.avoid_action
    )

    item["why_it_matters"] = (
        content.why_it_matters
    )

    return item
