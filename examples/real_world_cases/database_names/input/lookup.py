# Copyright (c) 2025, Marshall-Hallenbeck, NeffIsBack, zblurx, mpgn_x64
# Copyright (c) 2022, byt3bl33d3r
# All rights reserved. BSD-2-Clause; see ../LICENSE.


def collect_names(connection, query, domain, start_id=0):
    entries = []
    raw_output = connection.sql_query(query)
    for n, item in enumerate(raw_output):
        username = item[""]
        if username == "NULL":
            continue
        entries.append(
            {
                "rid": start_id + n,
                "domain": domain,
                "username": username.split("\\")[1],
            }
        )
    return entries
