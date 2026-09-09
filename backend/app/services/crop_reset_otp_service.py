import hashlib
import logging
import secrets
import uuid

from datetime import (
    datetime,
    timedelta,
    timezone
)

from app.models.crop_reset_verification import (
    CropResetVerification
)


OTP_EXPIRY_MINUTES = 5

MAX_ATTEMPTS = 5


def hash_otp(
    otp
):

    return hashlib.sha256(
        otp.encode("utf-8")
    ).hexdigest()


def generate_otp():

    return str(
        secrets.randbelow(
            900000
        )
        +
        100000
    )


def mask_phone(
    phone
):

    phone = str(
        phone or ""
    )

    if len(phone) <= 4:

        return "****"

    return (
        "*" * (
            len(phone) - 4
        )
        +
        phone[-4:]
    )


def send_crop_reset_sms(
    phone,
    otp
):

    # ========================================================
    # TEMPORARY SMS ABSTRACTION
    #
    # Replace this body with MSG91 / Twilio /
    # your SMS gateway.
    #
    # DO NOT return OTP from any production API.
    # ========================================================

    logging.info(
        "Crop reset OTP generated for "
        f"registered phone ending "
        f"{mask_phone(phone)}"
    )

    # TODO:
    # provider.send_sms(
    #     phone,
    #     f"Your crop reset OTP is {otp}"
    # )

    return True


def create_crop_reset_challenge(
    db,
    farmer_id,
    plot_id,
    crop_cycle_id,
    phone,
    reason
):

    # Invalidate previous unused challenges.

    previous = (
        db.query(
            CropResetVerification
        )
        .filter(
            CropResetVerification.farmer_id
            == farmer_id,

            CropResetVerification.plot_id
            == plot_id,

            CropResetVerification.used_at
            .is_(None)
        )
        .all()
    )

    now = datetime.now(
        timezone.utc
    )

    for row in previous:

        row.used_at = now

    otp = generate_otp()

    challenge = (
        CropResetVerification(

            challenge_uuid=
                str(uuid.uuid4()),

            farmer_id=
                farmer_id,

            plot_id=
                plot_id,

            crop_cycle_id=
                crop_cycle_id,

            otp_hash=
                hash_otp(otp),

            reason=
                reason,

            expires_at=
                now
                +
                timedelta(
                    minutes=
                        OTP_EXPIRY_MINUTES
                ),

            attempt_count=
                0,

            max_attempts=
                MAX_ATTEMPTS,

            is_verified=
                False
        )
    )

    db.add(
        challenge
    )

    db.commit()

    db.refresh(
        challenge
    )

    send_crop_reset_sms(
        phone=phone,
        otp=otp
    )

    return challenge


def verify_crop_reset_otp(
    db,
    challenge_uuid,
    farmer_id,
    plot_id,
    otp
):

    challenge = (
        db.query(
            CropResetVerification
        )
        .filter(
            CropResetVerification.challenge_uuid
            == challenge_uuid,

            CropResetVerification.farmer_id
            == farmer_id,

            CropResetVerification.plot_id
            == plot_id
        )
        .first()
    )

    if challenge is None:

        raise ValueError(
            "Invalid verification challenge"
        )

    if challenge.used_at is not None:

        raise ValueError(
            "Verification challenge already used"
        )

    now = datetime.now(
        timezone.utc
    )

    # Normalize timezone if DB driver returned naive timestamp.
    expires_at = (
        challenge.expires_at
    )

    if (
        expires_at.tzinfo
        is None
    ):

        expires_at = expires_at.replace(
            tzinfo=timezone.utc
        )

    if now > expires_at:

        raise ValueError(
            "Verification code expired"
        )

    if (
        challenge.attempt_count
        >=
        challenge.max_attempts
    ):

        raise ValueError(
            "Maximum verification attempts exceeded"
        )

    challenge.attempt_count += 1

    if (
        challenge.otp_hash
        !=
        hash_otp(otp)
    ):

        db.commit()

        raise ValueError(
            "Invalid verification code"
        )

    challenge.is_verified = True

    db.flush()

    return challenge
