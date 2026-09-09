from datetime import datetime

import app.models

from app.db.session import SessionLocal

from app.models.sensor_reading_processed import (
    SensorReadingProcessed
)


db = SessionLocal()


sample_data = [

    ("temperature", 37),

    ("humidity", 39.5),

    ("nitrogen", 6),

    ("phosphorus", 9),

    ("potassium", 18),

    ("soil_tem", 30.2),

    ("soil_moisture", 59.3),

    ("soil_ec", 324),

    ("soil_ph", 9.0),

    ("wind_speed", 6),

    ("wind_angle", 45),

    ("wind_direction", "North-East"),

    ("rain_gauge", 0),

    ("uv_light", 7)
]


for parameter, value in sample_data:

    # TEXT VALUES

    if isinstance(value, str):

        reading = SensorReadingProcessed(

            device_id=1,

            plot_id=1,

            parameter_name=parameter,

            text_value=value,

            recorded_at=datetime.utcnow()
        )

    # NUMERIC VALUES

    else:

        reading = SensorReadingProcessed(

            device_id=1,

            plot_id=1,

            parameter_name=parameter,

            numeric_value=value,

            parameter_value=value,

            recorded_at=datetime.utcnow()
        )

    db.add(reading)


db.commit()

print("Sample sensor data inserted successfully")