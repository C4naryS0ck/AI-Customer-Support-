import time

from pydantic_evals import Dataset

from evals.run_evals import dataset, run_pipeline

BATCH_SIZE = 3
WAIT_SECONDS = 65


def run_pipeline_for_evals(email: str):
    return run_pipeline(email)


for start in range(0, len(dataset.cases), BATCH_SIZE):
    batch_number = (start // BATCH_SIZE) + 1
    cases = dataset.cases[start:start + BATCH_SIZE]

    batch = Dataset(
        name=f"golden-emails-batch-{batch_number}",
        cases=cases,
        evaluators=dataset.evaluators,
    )

    print(f"\nRunning batch {batch_number}: cases {start + 1}-{start + len(cases)}")

    report = batch.evaluate_sync(
        run_pipeline_for_evals,
        max_concurrency=1,
    )

    report.print(
        include_input=False,
        include_output=True,
        include_durations=False,
    )

    if start + BATCH_SIZE < len(dataset.cases):
        print(f"Waiting {WAIT_SECONDS} seconds before next batch...")
        time.sleep(WAIT_SECONDS)