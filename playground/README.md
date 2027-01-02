# AI pipeline playground

This folder runs the production AI decision flow with a text question, without
Gmail, email sending, database event tracking, or FastAPI.

The AI agent still uses the knowledge base database, and the classifier/agent
still call their configured AI models.

## Jupyter

From the project root, start Jupyter and run:

```python
from playground.try_pipeline import QUESTION, try_pipeline, show_pipeline

trace = try_pipeline("My board loses air overnight.")
trace
```

If Jupyter was started from this `playground` folder, use:

```python
from try_pipeline import QUESTION, try_pipeline, show_pipeline

trace = try_pipeline("My board loses air overnight.")
trace
```

`try_pipeline()` returns a `PipelineTrace` Pydantic model with:

- `classification`: `Classification`
- `answer`: `AgentReply | None`
- `issue_step`: `str | None`
- `decision`: `Decision`

The `AgentReply` contains an optional nested `Issue` model.

To print every field as JSON:

```python
show_pipeline()
```

To inspect the data as a dictionary:

```python
trace.model_dump()
```

To change the question directly in the Python file, edit `QUESTION` in
`playground/try_pipeline.py`.

To use a question from Jupyter without editing the file, pass it to
`try_pipeline("...")`.
