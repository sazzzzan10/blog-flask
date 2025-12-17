import os

from flask import Flask

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    #  sets up the initial default configuration settings for the application
    app.config.from_mapping(
        SECRET_KEY="dev", #key is essential for security in Flask, used by Flask and its extensions to securely sign session cookies and other data
        DATABASE=os.path.join(app.instance_path, 'flask.sqlite'), #defines the file path for the SQLite database.
    )
    if test_config is None:
    #    If not testing, the application attempts to load configuration variables (e.g., SECRET_KEY, database credentials) from a config.py file within the application's instance folder. The silent=True argument means the program won't raise an error if the file doesn't exist.
        app.config.from_pyfile('config.py', silent=True)
    else:
        #The application loads the testing configurations, which likely override the default settings 
        app.config.from_mapping(test_config)

    # ensure the instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    # a simple page that says hello
    @app.route('/hello')
    def hello():
        return 'Hello, World!'

    from . import db
    db.init_app(app)
    from . import auth
    app.register_blueprint(auth.bp)
    
    return app