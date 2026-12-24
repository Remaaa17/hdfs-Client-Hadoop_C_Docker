# HDFS Client

Learn and use HDFS in your browser. The full guide with pictures is in the [main README](../README.md).

1. Open Docker Desktop.
2. Double-click `run.bat`. The first start installs three small packages.
3. The page opens at http://localhost:8500. Keep the black window open while you use it.

On Mac or Linux: `pip install -r requirements.txt`, then `python app.py`.

## Good to know

- **It only starts containers that already exist.** It never creates, recreates or removes one, because HDFS could then come back empty.
- **Only this computer can open the page.** Do not put it on a server: whoever opens it controls your containers.
- **Deleting in the GUI moves to a trash folder,** `/user/root/.Trash/client`. HBase tables and Kafka topics have no trash, so they ask you to type the name.
- **The lessons work in `/practice`** and are written in `bdc/lessons.json`.

## Tests

`pip install pytest`, then `pytest tests/test_units.py`. With the containers running, `tests/test_bench.py` also checks them when `BDC_BENCH=1` is set. It creates test files, a topic and a table and removes them again. How it is built: [docs/DESIGN.md](docs/DESIGN.md).
