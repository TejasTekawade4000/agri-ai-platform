#!/usr/bin/env python3

from app.db.database import SessionLocal

from app.models.crop_cycle import (
    CropCycle
)

from app.models.crop_cycle_stage_status import (
    CropCycleStageStatus
)

from app.lifecycle.lifecycle_service import (
    get_crop_lifecycle
)


def main():

    db = SessionLocal()

    try:

        cycles = (
            db.query(
                CropCycle
            )
            .filter(
                CropCycle.status == "active"
            )
            .all()
        )

        print(
            f"Active crop cycles: {len(cycles)}"
        )

        for cycle in cycles:

            lifecycle = get_crop_lifecycle(
                db=db,
                crop_cycle=cycle
            )

            status = (
                db.query(
                    CropCycleStageStatus
                )
                .filter(
                    CropCycleStageStatus.crop_cycle_id
                    == cycle.id
                )
                .first()
            )

            if status is None:

                status = (
                    CropCycleStageStatus(
                        crop_cycle_id=cycle.id
                    )
                )

                db.add(
                    status
                )

            old_day = (
                status.current_day
            )

            old_stage = (
                status.current_stage
            )

            status.current_day = (
                lifecycle[
                    "current_day"
                ]
            )

            status.current_stage = (
                lifecycle[
                    "current_stage"
                ]
            )

            print(
                f"Cycle={cycle.id} | "
                f"Day {old_day} -> "
                f"{status.current_day} | "
                f"Stage {old_stage} -> "
                f"{status.current_stage}"
            )

        db.commit()

        print(
            "Lifecycle synchronization completed."
        )

    except Exception:

        db.rollback()

        raise

    finally:

        db.close()


if __name__ == "__main__":
    main()
