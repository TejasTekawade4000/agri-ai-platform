from apscheduler.schedulers.blocking import BlockingScheduler

from app.workers.sensor_processor import process_sensor_data


scheduler = BlockingScheduler()


scheduler.add_job(
    process_sensor_data,
    "interval",
    minutes=1
)


print("Sensor Processor Scheduler Started...")


scheduler.start()