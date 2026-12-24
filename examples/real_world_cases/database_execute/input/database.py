# Copyright (c) 2008-2011, AQR Capital Management, LLC, Lambda Foundry, Inc.
# and PyData Development Team. All rights reserved.
# BSD-3-Clause; see ../LICENSE.


class SQLDatabase:
    def __init__(self, engine):
        self.connectable = engine

    def execute(self, *args, **kwargs):
        return self.connectable.execution_options().execute(*args, **kwargs)
