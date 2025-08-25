from crypt import methods
from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from flask_migrate import Migrate


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///test.db"
db = SQLAlchemy(app)
migrate = Migrate(app, db)


class ToDo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    date_created = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    due_date = db.Column(db.DateTime, nullable=True)

    def __repr__(self) -> str:
        return "<Task %r>" % self.id


with app.app_context():

    db.create_all()


@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "POST":
        task_content = request.form["content"]
        due_date_str = request.form['due_date']
        due_date = None
        if due_date_str:
            due_date = datetime.strptime(due_date_str, '%Y-%m-%dT%H:%M')

        new_task = ToDo(content=task_content, due_date=due_date)

        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect("/")
        except:
            return "There was a problem adding your task"

    tasks = ToDo.query.order_by(ToDo.date_created).all()
    return render_template("index.html", tasks=tasks)


@app.route("/delete/<int:id>")
def delete(id):
    task_to_delete = ToDo.query.get_or_404(id)

    try:
        db.session.delete(task_to_delete)
        db.session.commit()
        return redirect("/")
    except:
        return "There was a problem deleting task"


@app.route("/delete_all", methods=["POST"])
def delete_all_tasks():
    try:
        ToDo.query.delete()
        db.session.commit()
        return redirect("/")
    except:
        return "There was a problem deleting all tasks"


@app.route("/update/<int:id>", methods=["GET", "POST"])
def update(id):
    task_to_update = ToDo.query.get_or_404(id)

    if request.method == "POST":
        task_to_update.content = request.form["content"]
        due_date = request.form["due_date"]

        due_date_str = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
            except ValueError:
                pass
        try:
            db.session.commit()
            return redirect("/")
        except:
            return "There was a problem updating the task"
    return render_template("update.html", task=task_to_update)


if __name__ == "__main__":
    app.run(debug=True)
