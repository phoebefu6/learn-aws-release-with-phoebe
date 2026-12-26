"""The good new version. It also tells patients where to go."""


def handler(event, context):
    return {"version": context.function_version, "answer": "booked", "where": "Mill Lane 4, first floor"}
