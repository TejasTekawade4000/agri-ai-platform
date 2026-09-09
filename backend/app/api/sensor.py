from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def sensor_test():

    return {
        "message": "Sensor API Working"
    }