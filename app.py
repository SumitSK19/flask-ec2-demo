from flask import Flask

app = Flask(__name__)


@app.get("/")
def home():
    return """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Flask on EC2</title>
    <style>
      body { font: 1.1rem system-ui, sans-serif; max-width: 48rem; margin: 10vh auto; padding: 0 1.25rem; color: #172033; }
      main { border-left: .4rem solid #f0a53a; padding: 1rem 1.5rem; background: #f5f7fa; }
      code { background: #e6eaf0; padding: .15rem .35rem; border-radius: .25rem; }
    </style>
  </head>
  <body>
    <main>
      <h1>It works! 🎉</h1>
      <p>This Python Flask application is running in a Docker container on AWS EC2.</p>
      <p>Try <code>/health</code> to check the app health endpoint.</p>
    </main>
  </body>
</html>""", 200, {"Content-Type": "text/html; charset=utf-8"}


@app.get("/health")
def health():
    return {"status": "ok"}, 200


if __name__ == "__main__":
    # The development server is suitable for this learning demo only.
    app.run(host="0.0.0.0", port=5000)
