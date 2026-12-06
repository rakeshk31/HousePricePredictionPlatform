import time

from prefect.context import get_run_context

from house_price_platform.persistence.event_logger import (
    append_pipeline_event,
)
from pathlib import Path

from prefect import flow, task

from house_price_platform.pipeline.ingestion import run_ingestion
from house_price_platform.pipeline.preprocessing import run_preprocessing
from house_price_platform.pipeline.eda import run_eda, EDA_OUTPUT_DIR


@task(name="data-ingestion")
def ingestion_task():
    """Execute data ingestion and return a compact summary."""

    df, profile = run_ingestion()

    return {
        "status": "completed",
        "rows": profile["row_count"],
        "columns": profile["column_count"],
        "duplicates": profile["duplicate_rows"],
        "missing_values": profile["total_missing_values"],
    }


@task(name="data-preprocessing")
def preprocessing_task():
    """Execute preprocessing and return processing metadata."""

    cleaned_df, metadata = run_preprocessing()

    return {
        "status": "completed",
        "initial_rows": metadata["initial_rows"],
        "final_rows": metadata["final_rows"],
        "rows_removed": metadata["rows_removed"],
        "output_rows": len(cleaned_df),
    }



@task(name="exploratory-data-analysis")
def eda_task():

    # Capture existing files and their modification timestamps
    files_before = {}

    if EDA_OUTPUT_DIR.exists():
        files_before = {
            path.name: path.stat().st_mtime_ns
            for path in EDA_OUTPUT_DIR.iterdir()
            if path.is_file()
        }

    # Execute EDA
    run_eda()

    # Identify files created or modified during this execution
    files_after = {
        path.name: path.stat().st_mtime_ns
        for path in EDA_OUTPUT_DIR.iterdir()
        if path.is_file()
    }

    changed_files = [
        filename
        for filename, modified_time in files_after.items()
        if filename not in files_before
        or files_before[filename] != modified_time
    ]

    return {
        "status": "completed",
        "output_directory": str(EDA_OUTPUT_DIR),
        "generated_or_modified_files": changed_files,
        "file_count": len(changed_files),
    }



@flow(
    name="house-price-dataops",
    description="Automated ingestion, preprocessing and EDA workflow."
)

def run_logged_stage(stage_name, stage_function, flow_run_id):
    """
    Execute a Prefect task and record its outcome in the application event log.
    """

    start_time = time.perf_counter()

    append_pipeline_event({
        "event_type": "stage_started",
        "flow_run_id": flow_run_id,
        "flow_name": "house-price-dataops",
        "stage": stage_name,
        "status": "running",
    })

    try:
        result = stage_function()

        duration = round(time.perf_counter() - start_time, 3)

        append_pipeline_event({
            "event_type": "stage_completed",
            "flow_run_id": flow_run_id,
            "flow_name": "house-price-dataops",
            "stage": stage_name,
            "status": "completed",
            "duration_seconds": duration,
            "details": result,
        })

        return result

    except Exception as exc:
        duration = round(time.perf_counter() - start_time, 3)

        append_pipeline_event({
            "event_type": "stage_failed",
            "flow_run_id": flow_run_id,
            "flow_name": "house-price-dataops",
            "stage": stage_name,
            "status": "failed",
            "duration_seconds": duration,
            "error": str(exc),
        })

        raise

#def house_price_dataops_flow():
@flow(
    name="house-price-dataops",
    description="Automated ingestion, preprocessing and EDA workflow."
)
def house_price_dataops_flow():

    flow_run_id = str(get_run_context().flow_run.id)
    flow_start = time.perf_counter()

    append_pipeline_event({
        "event_type": "flow_started",
        "flow_run_id": flow_run_id,
        "flow_name": "house-price-dataops",
        "status": "running",
    })

    print("Starting House Price DataOps workflow")

    try:
        ingestion_result = run_logged_stage(
            "ingestion",
            ingestion_task,
            flow_run_id,
        )

        preprocessing_result = run_logged_stage(
            "preprocessing",
            preprocessing_task,
            flow_run_id,
        )

        eda_result = run_logged_stage(
            "eda",
            eda_task,
            flow_run_id,
        )

        summary = {
            "pipeline_status": "completed",
            "flow_run_id": flow_run_id,
            "ingestion": ingestion_result,
            "preprocessing": preprocessing_result,
            "eda": eda_result,
        }

        duration = round(time.perf_counter() - flow_start, 3)

        append_pipeline_event({
            "event_type": "flow_completed",
            "flow_run_id": flow_run_id,
            "flow_name": "house-price-dataops",
            "status": "completed",
            "duration_seconds": duration,
            "summary": summary,
        })

        print("\n========== DATAOPS EXECUTION SUMMARY ==========")
        print(summary)

        return summary

    except Exception as exc:
        duration = round(time.perf_counter() - flow_start, 3)

        append_pipeline_event({
            "event_type": "flow_failed",
            "flow_run_id": flow_run_id,
            "flow_name": "house-price-dataops",
            "status": "failed",
            "duration_seconds": duration,
            "error": str(exc),
        })

        raise



if __name__ == "__main__":
    house_price_dataops_flow.serve(
        name="house-price-dataops-deployment",
        interval=120,
        limit=1,
        tags=["house-price", "dataops", "assignment"],
        description="Runs house price ingestion, preprocessing and EDA every 120 seconds."
    )
