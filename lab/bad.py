"""The bad new version. It fails for about one booking in twenty, as in session 3."""
import random


def handler(event, context):
    if random.random() < 0.05:
        raise ValueError("no room for this doctor")
    return {"version": context.function_version, "answer": "booked", "where": "Mill Lane 4, first floor", "room": "2"}
