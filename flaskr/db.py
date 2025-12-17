import sqlite3
from datetime import datetime

import click
from flask import current_app, g


def get_db():
    if 'db' not in g:#a special object that is unique to each request. By storing the connection in g, you ensure that the same connection is reused if get_db is called multiple times during a single request, but different users/requests don't interfere with each other
        g.db = sqlite3.connect(
            current_app.config['DATABASE'],
            detect_types=sqlite3.PARSE_DECLTYPES #tells SQLite to look at the declared type of columns and convert them to Python types (like converting a TIMESTAMP string back into a Python datetime object automatically)
        )
        g.db.row_factory = sqlite3.Row #allows you to access query results by column name (like a dictionary) rather than just by index (like a tuple)

    return g.db


def close_db(e=None):
    db = g.pop('db', None) # Removes db from g, Prevents reuse after request ends

    if db is not None:
        db.close() #Closes SQLite connection cleanly

def init_db():
    db = get_db() #Gets a database connection

    with current_app.open_resource('schema.sql') as f:
        db.executescript(f.read().decode('utf8')) #reads all sql cmds from schema.sql and executes them


@click.command('init-db') #runs on cli cmd (flask init-db)
def init_db_command():
    """Clear the existing data and create new tables."""
    init_db()
    click.echo('Initialized the database.')


sqlite3.register_converter(
    "timestamp", lambda v: datetime.fromisoformat(v.decode()) #utomatically converts database values into Python datetime objects
)

def init_app(app):
    app.teardown_appcontext(close_db) #After every request or CLI command, call close_db()
    app.cli.add_command(init_db_command) #Adds your custom CLI command to Flask