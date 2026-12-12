def rate(records):
    previous, current = records[-2:]
    return (current["value"] - previous["value"]) / (current["ts"] - previous["ts"])
