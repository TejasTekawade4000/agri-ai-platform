from fastapi import HTTPException

from app.models.farm import Farm
from app.models.plot import Plot
from app.models.device_assignment import DeviceAssignment
from app.models.device_master import DeviceMaster


def require_farmer_plot(
    db,
    farmer_id: int,
    plot_id: int
):
    plot = (
        db.query(Plot)
        .join(
            Farm,
            Farm.id == Plot.farm_id
        )
        .filter(
            Plot.id == plot_id,
            Farm.farmer_id == farmer_id
        )
        .first()
    )

    if plot is None:
        raise HTTPException(
            status_code=404,
            detail="Plot not found for this farmer"
        )

    return plot


def get_plot_device_assignments(
    db,
    farmer_id: int,
    plot_id: int
):
    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    return (
        db.query(
            DeviceAssignment,
            DeviceMaster
        )
        .join(
            DeviceMaster,
            DeviceMaster.id
            == DeviceAssignment.device_id
        )
        .filter(
            DeviceAssignment.farmer_id
            == farmer_id,

            DeviceAssignment.plot_id
            == plot_id
        )
        .all()
    )


def get_plot_device_ids(
    db,
    farmer_id: int,
    plot_id: int
):
    rows = get_plot_device_assignments(
        db,
        farmer_id,
        plot_id
    )

    return [
        device.id
        for assignment, device in rows
    ]


def get_plot_device_imeis(
    db,
    farmer_id: int,
    plot_id: int
):
    rows = get_plot_device_assignments(
        db,
        farmer_id,
        plot_id
    )

    return [
        device.imei
        for assignment, device in rows
        if device.imei
    ]


def require_plot_device(
    db,
    farmer_id: int,
    plot_id: int,
    device_id: int
):
    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    row = (
        db.query(
            DeviceAssignment,
            DeviceMaster
        )
        .join(
            DeviceMaster,
            DeviceMaster.id
            == DeviceAssignment.device_id
        )
        .filter(
            DeviceAssignment.farmer_id
            == farmer_id,

            DeviceAssignment.plot_id
            == plot_id,

            DeviceAssignment.device_id
            == device_id
        )
        .first()
    )

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Device is not assigned to this plot"
        )

    return row
