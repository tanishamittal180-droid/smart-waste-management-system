from datetime import datetime
import random

from database import insert_data

BIN_HEIGHT = 100

BINS = [
    "Bin-1",
    "Bin-2",
    "Bin-3",
    "Bin-4",
    "Bin-5"
]


def calculate_health(fill,temp,gas):

    score = 100

    score -= fill * 0.3
    score -= gas * 0.2

    if temp > 40:
        score -= 10

    return max(round(score,2),0)


def calculate_risk(fill,temp,gas):

    if fill >= 90:
        return "Critical"

    if gas >= 80:
        return "Critical"

    if temp >= 45:
        return "Critical"

    if fill >= 70:
        return "High"

    if gas >= 60:
        return "High"

    return "Normal"


def generate_readings():

    for bin_id in BINS:

        distance = random.randint(5,100)

        fill_percentage = round(
            ((BIN_HEIGHT-distance)/BIN_HEIGHT)*100,
            2
        )

        temperature = round(
            random.uniform(20,50),
            1
        )

        humidity = round(
            random.uniform(30,90),
            1
        )

        gas_level = round(
            random.uniform(10,100),
            1
        )

        health_score = calculate_health(
            fill_percentage,
            temperature,
            gas_level
        )

        risk_level = calculate_risk(
            fill_percentage,
            temperature,
            gas_level
        )

        if fill_percentage < 40:
            status = "Empty"

        elif fill_percentage < 80:
            status = "Half Full"

        else:
            status = "Full"

        alert = (
            "YES"
            if risk_level == "Critical"
            else "NO"
        )

        data = {

            "timestamp":
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

            "bin_id": bin_id,

            "distance": distance,

            "fill_percentage":
            fill_percentage,

            "temperature":
            temperature,

            "humidity":
            humidity,

            "gas_level":
            gas_level,

            "health_score":
            health_score,

            "risk_level":
            risk_level,

            "status":
            status,

            "alert":
            alert
        }

        insert_data(data)